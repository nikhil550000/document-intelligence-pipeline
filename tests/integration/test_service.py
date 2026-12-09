"""Tests for the service run and for uploads read by the worker that takes them."""

import hashlib
import json
import threading
import time
from collections.abc import Callable
from contextlib import AbstractContextManager
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Any
from uuid import UUID

import psycopg
import pytest
from opentelemetry.sdk.trace.export.in_memory_span_exporter import (
    InMemorySpanExporter,
)
from worker_runs import (
    CODE,
    FAST_CONFIG,
    FakeProvider,
    finished_spans,
    response,
    start_worker,
)

from docintel import worker
from docintel.domain.record import SCHEMA_VERSION
from docintel.parsing.pdfium import PARSER_VERSION
from docintel.pipeline import longest_job, longest_reading, run_config_from
from docintel.storage.clients import add_client
from docintel.storage.jobs import Job, add_jobs, claim_job, mark_succeeded
from docintel.storage.objects import put_object
from docintel.storage.runs import add_run, close_service_run

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client

HOUR = timedelta(hours=1)


def open_service_run(connection: psycopg.Connection) -> UUID:
    """Opens a service run of the fast configuration."""
    return add_run(
        connection,
        "pdfium-deepseek-flash",
        FAST_CONFIG,
        PARSER_VERSION,
        "0" * 40,
        CODE,
        "uploads",
        Decimal(1),
        False,
        service=True,
    )


def add_upload(
    connection: psycopg.Connection,
    s3_client: "S3Client",
    bucket: str,
    pdf: bytes,
    client_name: str = "firm-a",
) -> UUID:
    """Stores a client's PDF and its row, with no text read from it yet."""
    client_id = add_client(connection, client_name, 60, 100)
    put_object(s3_client, bucket, pdf)
    row = connection.execute(
        "INSERT INTO documents (sha256, file_name, byte_size, client_id)"
        " VALUES (%s, 'upload.pdf', %s, %s) RETURNING id",
        (hashlib.sha256(pdf).hexdigest(), len(pdf), client_id),
    ).fetchone()
    assert row is not None
    document_id: UUID = row[0]
    return document_id


def run_status(connection: psycopg.Connection, run_id: UUID) -> str:
    """The run's status."""
    row = connection.execute("SELECT status FROM runs WHERE id = %s", (run_id,))
    found = row.fetchone()
    assert found is not None
    status: str = found[0]
    return status


def test_one_service_run_is_open_at_a_time(connection: psycopg.Connection) -> None:
    """A second opens only once the first is closed."""
    first = open_service_run(connection)
    with pytest.raises(psycopg.errors.UniqueViolation):
        open_service_run(connection)

    assert close_service_run(connection) == first
    assert close_service_run(connection) is None
    assert open_service_run(connection) != first


def test_a_service_run_waits_for_uploads_until_it_is_closed(
    connection: psycopg.Connection,
    s3_client: "S3Client",
    bucket: str,
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """An empty queue does not end it; once closed, its last job does."""
    run_id = open_service_run(connection)
    first = add_upload(connection, s3_client, bucket, pdf_of_pages(["Alpha"]))
    second = add_upload(connection, s3_client, bucket, pdf_of_pages(["Beta"]), "b")

    add_jobs(connection, run_id, [first], "pdfium")
    job = claim_job(connection, HOUR, CODE)
    assert job is not None
    mark_succeeded(connection, job)
    assert run_status(connection, run_id) == "running"

    add_jobs(connection, run_id, [second], "pdfium")
    close_service_run(connection)
    assert run_status(connection, run_id) == "running"
    job = claim_job(connection, HOUR, CODE)
    assert job is not None
    mark_succeeded(connection, job)
    assert run_status(connection, run_id) == "complete"

    open_service_run(connection)
    empty = close_service_run(connection)
    assert empty is not None
    assert run_status(connection, empty) == "complete"


def test_only_a_scan_worker_takes_the_jobs_docling_reads(
    connection: psycopg.Connection,
    s3_client: "S3Client",
    bucket: str,
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """A scan worker takes nothing else, and no other worker takes a scan."""
    run_id = open_service_run(connection)
    scan = add_upload(connection, s3_client, bucket, pdf_of_pages(["Alpha"]))
    text = add_upload(connection, s3_client, bucket, pdf_of_pages(["Beta"]), "b")
    add_jobs(connection, run_id, [scan], "docling")
    add_jobs(connection, run_id, [text], "pdfium")

    taken_by_scan_worker = claim_job(connection, HOUR, CODE, scans=True)
    assert taken_by_scan_worker is not None
    assert taken_by_scan_worker.document_id == scan
    assert claim_job(connection, HOUR, CODE, scans=True) is None

    taken = claim_job(connection, HOUR, CODE)
    assert taken is not None
    assert taken.document_id == text
    assert claim_job(connection, HOUR, CODE) is None


def work_until_jobs_end(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    provider: FakeProvider,
) -> list[str]:
    """Runs a worker until no job waits or runs, as a service run never ends."""
    stop = threading.Event()
    outcomes: list[str] = []
    thread = start_worker(database_url, s3_client, bucket, provider, stop, outcomes)
    deadline = time.monotonic() + 30
    try:
        while connection.execute(
            "SELECT 1 FROM jobs WHERE state IN ('queued', 'running')"
        ).fetchone():
            if time.monotonic() > deadline:
                raise TimeoutError("the jobs did not end")
            time.sleep(0.05)
    finally:
        stop.set()
        thread.join()
    return outcomes


def test_a_worker_reads_an_upload_then_answers_it_within_one_time_limit(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
    spans: InMemorySpanExporter,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The text is stored as a CUAD contract's is; the time limit counts reading."""
    longests = []
    real_heartbeat = worker.heartbeat

    def recording_heartbeat(
        connection: psycopg.Connection, job: Job, longest: timedelta
    ) -> AbstractContextManager[None]:
        longests.append(longest)
        return real_heartbeat(connection, job, longest)

    monkeypatch.setattr(worker, "heartbeat", recording_heartbeat)
    run_id = open_service_run(connection)
    document_id = add_upload(connection, s3_client, bucket, pdf_of_pages(["Alpha"]))
    add_jobs(connection, run_id, [document_id], "pdfium")
    empty_record["non_compete"] = {"evidence": [{"text": "Alpha"}], "present": True}
    provider = FakeProvider(lambda request: response(json.dumps(empty_record)))

    outcomes = work_until_jobs_end(
        connection, database_url, s3_client, bucket, provider
    )

    assert outcomes == ["valid"]
    assert "Alpha" in provider.requests[0]
    texts = connection.execute(
        "SELECT parser, parser_version FROM parsed_texts WHERE document_id = %s",
        (document_id,),
    ).fetchall()
    assert texts == [("pdfium", PARSER_VERSION)]
    reading = longest_reading("pdfium", 1)
    assert longests == [reading, reading + longest_job(run_config_from(FAST_CONFIG), 1)]
    assert "parse" in finished_spans(spans)
    assert run_status(connection, run_id) == "running"


def test_each_change_of_an_upload_job_names_its_client_and_what_answers_it(
    connection: psycopg.Connection,
    s3_client: "S3Client",
    bucket: str,
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """So the audit rows tell who and what, also once the document is gone."""
    run_id = open_service_run(connection)
    document_id = add_upload(connection, s3_client, bucket, pdf_of_pages(["Alpha"]))
    add_jobs(connection, run_id, [document_id], "pdfium")
    job = claim_job(connection, HOUR, CODE)
    assert job is not None
    mark_succeeded(connection, job)

    rows = connection.execute(
        "SELECT event, clients.name, model, prompt_version, schema_version"
        " FROM audit_events JOIN clients ON clients.id = audit_events.client_id"
        " WHERE job_id IS NOT NULL ORDER BY audit_events.id"
    ).fetchall()
    model = FAST_CONFIG["model"]["name"]
    prompt = str(FAST_CONFIG["prompt_version"])
    assert rows == [
        (event, "firm-a", model, prompt, SCHEMA_VERSION)
        for event in ["queued", "started", "succeeded"]
    ]
