"""Runs workers on small made-up contracts, with a fake model, for the tests."""

import threading
import time
from collections.abc import Callable
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING, Any
from uuid import UUID

import httpx2
import openai
import psycopg
from opentelemetry.sdk.trace import ReadableSpan
from opentelemetry.sdk.trace.export.in_memory_span_exporter import (
    InMemorySpanExporter,
)

from docintel import worker
from docintel.extraction.prices import PRICES_PATH, read_prices
from docintel.parsing.pdfium import PARSER_NAME, PARSER_VERSION
from docintel.pipeline import (
    PACKAGE_FOLDER,
    hash_of_code,
    read_run_config,
    store_contract,
)
from docintel.storage.jobs import add_jobs
from docintel.storage.runs import add_run, find_stored_text

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client

CONFIG, CONFIG_AS_READ = read_run_config(Path("configs") / "pdfium-deepseek-flash.toml")
# Two attempts at the model and no wait between them, so a failure is quick.
FAST_CONFIG = {
    **CONFIG_AS_READ,
    "retries": {"timeout_seconds": 300, "max_attempts": 2, "first_wait_seconds": 0},
}
PRICES = read_prices(PRICES_PATH, CONFIG.model.model)
CODE = hash_of_code(PACKAGE_FOLDER, PRICES_PATH)

type Handler = Callable[[httpx2.Request], httpx2.Response]


def response(content: str, finish_reason: str = "stop") -> httpx2.Response:
    """A provider's answer with the given content and made-up token counts."""
    body = {
        "id": "1",
        "object": "chat.completion",
        "created": 1,
        "model": CONFIG.model.model,
        "choices": [
            {
                "index": 0,
                "finish_reason": finish_reason,
                "message": {"role": "assistant", "content": content},
            }
        ],
        "usage": {
            "prompt_tokens": 3000,
            "completion_tokens": 900,
            "total_tokens": 3900,
        },
    }
    return httpx2.Response(200, json=body)


class FakeProvider:
    """Answers every request with `handler`, and keeps each request's body."""

    def __init__(self, handler: Handler) -> None:
        """Starts with no request seen."""
        self.handler = handler
        self.requests: list[str] = []

    def answer(self, request: httpx2.Request) -> httpx2.Response:
        """Keeps the request, then answers it."""
        self.requests.append(request.content.decode())
        return self.handler(request)

    def sdk_for(self, base_url: str) -> openai.OpenAI:
        """The SDK whose requests come here, whatever the address."""
        return openai.OpenAI(
            base_url=base_url,
            api_key="test-key",
            max_retries=0,
            http_client=httpx2.Client(transport=httpx2.MockTransport(self.answer)),
        )


def store(
    connection: psycopg.Connection,
    s3_client: "S3Client",
    bucket: str,
    make_pdf: Callable[[list[str]], bytes],
    words: list[str],
) -> list[UUID]:
    """Stores one small contract for each word, and returns their documents."""
    document_ids = []
    for word in words:
        file_name = f"{word}.pdf"
        store_contract(
            connection, s3_client, bucket, file_name, make_pdf([word]), PARSER_NAME
        )
        stored = find_stored_text(connection, file_name, PARSER_NAME, PARSER_VERSION)
        assert stored is not None
        document_ids.append(stored.document_id)
    return document_ids


def queue_run(
    connection: psycopg.Connection,
    document_ids: list[UUID],
    ceiling: Decimal,
    config: dict[str, Any] = FAST_CONFIG,
    trace_contract_text: bool = False,
    parser_version: str = PARSER_VERSION,
) -> UUID:
    """Writes a run, of the fast configuration unless told, with a job per document."""
    run_id = add_run(
        connection,
        "pdfium-deepseek-flash",
        config,
        parser_version,
        "0" * 40,
        CODE,
        "smoke",
        ceiling,
        trace_contract_text,
    )
    add_jobs(connection, run_id, document_ids)
    return run_id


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


def start_worker(
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    provider: FakeProvider,
    stop: threading.Event,
    outcomes: list[str],
) -> threading.Thread:
    """Starts a worker in a thread of its own, with its own two connections."""

    def work() -> None:
        with (
            psycopg.connect(database_url, autocommit=True) as connection,
            psycopg.connect(database_url, autocommit=True) as heartbeat_connection,
        ):
            worker.run_worker(
                connection,
                heartbeat_connection,
                s3_client,
                bucket,
                provider.sdk_for,
                CODE,
                stop,
                on_job=lambda job, outcome: outcomes.append(outcome),
            )

    thread = threading.Thread(target=work)
    thread.start()
    return thread


def work_until_run_ends(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    run_id: UUID,
    provider: FakeProvider,
    workers: int = 1,
) -> list[list[str]]:
    """Runs workers until the run is no longer running; returns each one's outcomes.

    Raises:
        TimeoutError: The run is still running after 30 seconds.
    """
    stop = threading.Event()
    outcomes: list[list[str]] = [[] for _ in range(workers)]
    threads = []
    for own_outcomes in outcomes:
        threads.append(
            start_worker(database_url, s3_client, bucket, provider, stop, own_outcomes)
        )
    deadline = time.monotonic() + 30
    try:
        while run_status(connection, run_id) == "running":
            if time.monotonic() > deadline:
                raise TimeoutError(f"run {run_id} did not end")
            time.sleep(0.05)
    finally:
        stop.set()
        for thread in threads:
            thread.join()
    return outcomes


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


def run_status(connection: psycopg.Connection, run_id: UUID) -> str:
    """The run's status."""
    row = connection.execute("SELECT status FROM runs WHERE id = %s", (run_id,))
    found = row.fetchone()
    assert found is not None
    status: str = found[0]
    return status


def extraction_rows(connection: psycopg.Connection, run_id: UUID) -> list[Any]:
    """Each extraction of the run: status, reason, cache, tokens, cost, response."""
    return connection.execute(
        "SELECT documents.file_name, status, failure_reason, from_cache,"
        " input_tokens, output_tokens, cost_usd, record IS NOT NULL, response_sha256"
        " FROM extractions JOIN documents ON documents.id = extractions.document_id"
        " WHERE run_id = %s ORDER BY documents.file_name",
        (run_id,),
    ).fetchall()


def stored_problems(connection: psycopg.Connection) -> list[Any]:
    """Each problem stored, in order: output, layer, rule, field and severity."""
    return connection.execute(
        "SELECT output_kind, layer, rule, field_name, severity FROM validation_issues"
        " ORDER BY extraction_id, output_kind, position"
    ).fetchall()


def finished_spans(exporter: InMemorySpanExporter) -> dict[str, list[ReadableSpan]]:
    """Each finished span, by its name, in the order they started."""
    by_name: dict[str, list[ReadableSpan]] = {}
    in_order = sorted(exporter.get_finished_spans(), key=lambda span: span.start_time)
    for span in in_order:
        by_name.setdefault(span.name, []).append(span)
    return by_name


def texts_in(by_name: dict[str, list[ReadableSpan]]) -> list[str]:
    """Every piece of text the spans carry: attributes, statuses and events."""
    texts = []
    for spans_of_name in by_name.values():
        for span in spans_of_name:
            values = list((span.attributes or {}).values())
            for event in span.events:
                values.extend((event.attributes or {}).values())
            for value in values:
                if isinstance(value, tuple):
                    texts.extend(str(item) for item in value)
                else:
                    texts.append(str(value))
            texts.append(span.status.description or "")
    return texts


def parent_of(span: ReadableSpan) -> int | None:
    """The id of the span's parent, or None for a trace's first span."""
    if span.parent is None:
        return None
    return span.parent.span_id
