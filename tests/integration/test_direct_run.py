"""Tests for a run that sends a picture of each page and no parser's text."""

import hashlib
import json
from collections.abc import Callable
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

from docintel.extraction import page_pictures
from docintel.parsing.pdfium import PARSER_NAME
from docintel.parsing.scanned_copy import make_scanned_copy
from docintel.pipeline import store_contract

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client

DIRECT_CONFIG = {**FAST_CONFIG, "parser": "direct"}


def test_a_copy_is_sent_as_pictures_and_grounded_against_its_original(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """The copy of "Alpha" holds no text, yet the quote "Alpha" is found."""
    pdf = pdf_of_pages(["Alpha"])
    (original_id,) = store(connection, s3_client, bucket, lambda _: pdf, ["Alpha"])
    copy = make_scanned_copy(pdf, hashlib.sha256(pdf).hexdigest())
    store_contract(
        connection,
        s3_client,
        bucket,
        "Alpha scanned.pdf",
        copy,
        PARSER_NAME,
        made_from=original_id,
    )
    (copy_id,) = connection.execute(
        "SELECT id FROM documents WHERE made_from = %s", (original_id,)
    ).fetchone()
    empty_record["non_compete"] = {"evidence": [{"text": "Alpha"}], "present": True}
    provider = FakeProvider(lambda request: response(json.dumps(empty_record)))
    run_id = queue_run(connection, [copy_id], Decimal(1), config=DIRECT_CONFIG)

    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, provider)

    (row,) = extraction_rows(connection, run_id)
    assert row[1] == "valid"
    (request,) = provider.requests
    (user_message,) = json.loads(request)["messages"][1:]
    (part,) = user_message["content"]
    assert part["image_url"]["url"].startswith("data:image/jpeg;base64,")
    assert "Alpha" not in request
    document_id = connection.execute(
        "SELECT document_id FROM extractions WHERE run_id = %s", (run_id,)
    ).fetchone()
    assert document_id == (copy_id,)


def test_a_contract_too_long_to_send_fails_at_once_without_a_call(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    pdf_of_pages: Callable[[list[str]], bytes],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Two pages against a limit of one picture: another attempt would only repeat."""
    monkeypatch.setattr(page_pictures, "MOST_PICTURES", 1)
    pdf = pdf_of_pages(["Alpha", "Beta"])
    documents = store(connection, s3_client, bucket, lambda _: pdf, ["Alpha"])
    provider = FakeProvider(lambda request: response("{}"))
    run_id = queue_run(connection, documents, Decimal(1), config=DIRECT_CONFIG)

    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, provider)

    (row,) = extraction_rows(connection, run_id)
    assert row[1:3] == ("failed", "2 pages, over the 1 pictures one request may hold")
    assert provider.requests == []
    attempts = connection.execute(
        "SELECT attempt FROM jobs WHERE run_id = %s", (run_id,)
    ).fetchone()
    assert attempts == (1,)
