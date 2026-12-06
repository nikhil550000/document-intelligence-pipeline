"""Tests that a run reads, and grounds against, the text of the parser it names."""

import json
from collections.abc import Callable
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import psycopg
import pytest
from worker_runs import (
    FAST_CONFIG,
    FakeProvider,
    extraction_rows,
    queue_run,
    response,
    store,
    work_until_run_ends,
)

from docintel.storage import jobs
from docintel.storage.documents import add_parsed_text
from docintel.storage.objects import put_object

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client

DOCLING_CONFIG = {**FAST_CONFIG, "parser": "docling"}
# Made up, so that the test needs no Docling.
DOCLING_VERSION = "docling for the tests"


def test_a_run_naming_docling_reads_and_grounds_against_doclings_text(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """PDFium reads "Alpha" and Docling "Gamma": the model gets and quotes "Gamma"."""
    (document_id,) = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha"])
    text_sha256 = put_object(s3_client, bucket, json.dumps(["Gamma"]).encode())
    add_parsed_text(
        connection, document_id, "docling", DOCLING_VERSION, text_sha256, 2.5
    )
    empty_record["non_compete"] = {"evidence": [{"text": "Gamma"}], "present": True}
    provider = FakeProvider(lambda request: response(json.dumps(empty_record)))
    run_id = queue_run(
        connection,
        [document_id],
        Decimal(1),
        config=DOCLING_CONFIG,
        parser_version=DOCLING_VERSION,
    )

    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, provider)

    (row,) = extraction_rows(connection, run_id)
    assert row[1] == "valid"
    (request,) = provider.requests
    assert "Gamma" in request
    assert "Alpha" not in request
    parse_seconds = connection.execute(
        "SELECT parse_seconds FROM extractions WHERE run_id = %s", (run_id,)
    ).fetchone()
    assert parse_seconds == (2.5,)


def test_a_contract_without_text_from_the_runs_parser_fails_with_the_reason(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    pdf_of_pages: Callable[[list[str]], bytes],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Only PDFium has read the contract, so a Docling run has nothing to send."""
    monkeypatch.setattr(jobs, "WAITS_BETWEEN_ATTEMPTS", (timedelta(0), timedelta(0)))
    documents = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha"])
    provider = FakeProvider(lambda request: response("{}"))
    run_id = queue_run(
        connection,
        documents,
        Decimal(1),
        config=DOCLING_CONFIG,
        parser_version=DOCLING_VERSION,
    )

    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, provider)

    (row,) = extraction_rows(connection, run_id)
    assert row[1:3] == ("failed", f"no text read by docling {DOCLING_VERSION}")
    assert provider.requests == []


def test_a_contract_with_no_text_fails_at_once_without_a_call(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """A blank page, as PDFium reads a scan: nothing is sent, and it is not retried."""
    pdf = pdf_of_pages([""])
    documents = store(connection, s3_client, bucket, lambda _: pdf, ["Blank"])
    provider = FakeProvider(lambda request: response("{}"))
    run_id = queue_run(connection, documents, Decimal(1))

    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, provider)

    (row,) = extraction_rows(connection, run_id)
    assert row[1:3] == (
        "failed",
        "no text to send: pdfium read no letter in the PDF, which needs a parser"
        " with OCR",
    )
    assert provider.requests == []
    attempts = connection.execute(
        "SELECT attempt FROM jobs WHERE run_id = %s", (run_id,)
    ).fetchone()
    assert attempts == (1,)
