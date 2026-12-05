"""Tests that a scanned copy is stored as its own document, scored as its PDF."""

import json
from collections.abc import Callable
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import psycopg
from worker_runs import FakeProvider, queue_run, response, work_until_run_ends

from docintel.parsing.pdfium import PARSER_NAME, PARSER_VERSION
from docintel.parsing.scanned_copy import make_scanned_copy
from docintel.pipeline import store_contract
from docintel.storage.runs import find_stored_text
from docintel.storage.scores import read_extractions

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client


def test_a_copy_names_its_pdf_and_its_contract_is_read_as_that_pdf(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """The copy has a hash and a row of its own; a run on it reports the original."""
    pdf = pdf_of_pages(["Alpha"])
    store_contract(connection, s3_client, bucket, "alpha.pdf", pdf, PARSER_NAME)
    original = find_stored_text(connection, "alpha.pdf", PARSER_NAME, PARSER_VERSION)
    assert original is not None
    copy = make_scanned_copy(pdf, "a" * 64)
    parsed = store_contract(
        connection,
        s3_client,
        bucket,
        "alpha scanned.pdf",
        copy,
        PARSER_NAME,
        original.document_id,
    )
    stored = find_stored_text(
        connection, "alpha scanned.pdf", PARSER_NAME, PARSER_VERSION
    )
    assert stored is not None
    made_from = connection.execute(
        "SELECT made_from FROM documents WHERE id = %s", (stored.document_id,)
    ).fetchone()

    assert parsed is not None
    assert parsed.pages == ("",)
    assert stored.document_id != original.document_id
    assert made_from == (original.document_id,)

    provider = FakeProvider(lambda request: response(json.dumps(empty_record)))
    run_id = queue_run(connection, [stored.document_id], Decimal(1))
    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, provider)

    (extraction,) = read_extractions(connection, run_id)
    assert extraction.document_id == stored.document_id
    assert extraction.file_name == "alpha.pdf"
