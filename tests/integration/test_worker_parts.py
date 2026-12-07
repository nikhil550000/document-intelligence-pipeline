"""Tests for a contract too long for one request, answered in parts by a fake model."""

import json
from collections.abc import Callable
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import httpx2
import psycopg
import pytest
from opentelemetry.sdk.trace.export.in_memory_span_exporter import (
    InMemorySpanExporter,
)
from worker_runs import (
    CONFIG,
    FAST_CONFIG,
    FakeProvider,
    finished_spans,
    parent_of,
    queue_run,
    response,
    work_until_run_ends,
)

from docintel.extraction.request import build_request, request_sha256
from docintel.parsing.pdfium import PARSER_NAME, PARSER_VERSION
from docintel.pipeline import store_contract
from docintel.storage import jobs
from docintel.storage.objects import get_object, put_object
from docintel.storage.runs import add_cached_response, find_stored_text

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client

# The title and the parties, then three numbered sections, a page each.
PAGES = [
    "Sales Agreement between Alpha Inc and Beta LLC",
    "1. Alpha shall not compete with Beta.",
    "2. This Agreement is governed by the laws of Nevada.",
    "3. Beta may audit the books of Alpha.",
]
# At 2.5 bytes a token, one section with the opening in front of it fits, and not two.
SMALL_WINDOW = {**FAST_CONFIG, "max_contract_tokens": 44}


def store_pdf(
    connection: psycopg.Connection,
    s3_client: "S3Client",
    bucket: str,
    make_pdf: Callable[[list[str]], bytes],
    pages: list[str],
) -> tuple[Any, tuple[str, ...]]:
    """Stores the contract, and returns its document and the text PDFium read."""
    store_contract(connection, s3_client, bucket, "a.pdf", make_pdf(pages), PARSER_NAME)
    stored = find_stored_text(connection, "a.pdf", PARSER_NAME, PARSER_VERSION)
    assert stored is not None
    text = tuple(json.loads(get_object(s3_client, bucket, stored.text_sha256)))
    return stored.document_id, text


def answers_by_section(empty_record: dict[str, Any]) -> FakeProvider:
    """Answers each part from the section it holds; each part names both parties.

    The third part reads the governing law otherwise than the second, so the
    parts disagree on it.
    """
    parties = {
        "evidence": [{"text": "between Alpha Inc and Beta LLC"}],
        "names": ["Alpha Inc", "Beta LLC"],
    }

    def answer(request: httpx2.Request) -> httpx2.Response:
        body = request.content.decode()
        record = {**empty_record, "parties": parties}
        if "not compete" in body:
            record["non_compete"] = {
                "evidence": [{"text": "Alpha shall not compete with Beta."}],
                "present": True,
            }
        elif "laws of Nevada" in body:
            record["governing_law"] = {
                "evidence": [{"text": "laws of Nevada"}],
                "value": "Nevada",
            }
        else:
            record["audit_rights"] = {
                "evidence": [{"text": "Beta may audit the books of Alpha."}],
                "present": True,
            }
            record["governing_law"] = {
                "evidence": [{"text": "the books of Alpha"}],
                "value": "Alpha",
            }
        return response(json.dumps(record))

    return FakeProvider(answer)


def test_a_contract_split_into_three_parts_gives_one_merged_record(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """Three requests, three answers stored by part, and one record of the whole.

    Each quote's page is the contract's, though parts 2 and 3 start with page 1's
    opening. The disagreement on the governing law is a warning, so the record
    needs no reviewer.
    """
    document, _ = store_pdf(connection, s3_client, bucket, pdf_of_pages, PAGES)
    provider = answers_by_section(empty_record)
    run_id = queue_run(connection, [document], Decimal(1), config=SMALL_WINDOW)

    (outcomes,) = work_until_run_ends(
        connection, database_url, s3_client, bucket, run_id, provider
    )

    assert outcomes == ["valid"]
    assert len(provider.requests) == 3
    for request in provider.requests[1:]:
        assert "Sales Agreement between Alpha Inc and Beta LLC" in request
    row = connection.execute(
        "SELECT id, status, parts, input_tokens, record FROM extractions"
    ).fetchone()
    assert row is not None
    extraction_id, status, parts, input_tokens, record = row
    assert (status, parts, input_tokens) == ("valid", 3, 3 * 3000)
    assert record["parties"]["names"] == ["Alpha Inc", "Beta LLC"]
    assert record["parties"]["evidence"] == [
        {"text": "between Alpha Inc and Beta LLC", "page": 1}
    ]
    assert record["non_compete"]["evidence"] == [
        {"text": "Alpha shall not compete with Beta.", "page": 2}
    ]
    assert record["governing_law"] == {
        "evidence": [{"text": "laws of Nevada", "page": 3}],
        "value": "Nevada",
    }
    assert record["audit_rights"]["present"] is True
    outputs = connection.execute(
        "SELECT part, kind, record -> 'governing_law' -> 'evidence' FROM model_outputs"
        " WHERE extraction_id = %s ORDER BY part",
        (extraction_id,),
    ).fetchall()
    assert outputs == [
        (1, "first", []),
        (2, "first", [{"text": "laws of Nevada", "page": 3}]),
        (3, "first", [{"text": "the books of Alpha", "page": 4}]),
    ]
    merged_problems = connection.execute(
        "SELECT layer, rule, field_name, severity FROM merged_record_issues"
    ).fetchall()
    assert merged_problems == [("merge", "parts_disagree", "governing_law", "warning")]


def test_each_part_has_a_span_under_the_contract(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
    spans: InMemorySpanExporter,
) -> None:
    """The parts' answers hang from their parts; the merge from the contract."""
    document, _ = store_pdf(connection, s3_client, bucket, pdf_of_pages, PAGES)
    run_id = queue_run(connection, [document], Decimal(1), config=SMALL_WINDOW)

    work_until_run_ends(
        connection,
        database_url,
        s3_client,
        bucket,
        run_id,
        answers_by_section(empty_record),
    )

    by_name = finished_spans(spans)
    (contract,) = by_name["contract"]
    numbers = []
    for part, extract in zip(by_name["part"], by_name["extract"], strict=True):
        assert parent_of(part) == contract.context.span_id
        assert parent_of(extract) == part.context.span_id
        attributes = part.attributes
        assert attributes is not None
        numbers.append((attributes["docintel.part"], attributes["docintel.parts"]))
    assert numbers == [(1, 3), (2, 3), (3, 3)]
    (merge,) = by_name["merge"]
    assert parent_of(merge) == contract.context.span_id


def test_a_part_whose_calls_all_fail_fails_the_contract_and_names_the_part(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Part 2 is busy every time; part 1 is paid for once, then read from the cache."""
    monkeypatch.setattr(jobs, "WAITS_BETWEEN_ATTEMPTS", (timedelta(0), timedelta(0)))
    document, _ = store_pdf(connection, s3_client, bucket, pdf_of_pages, PAGES)
    answering = answers_by_section(empty_record)

    def busy_on_the_second_part(request: httpx2.Request) -> httpx2.Response:
        if "laws of Nevada" in request.content.decode():
            return httpx2.Response(503, json={"error": {"message": "busy"}})
        return answering.handler(request)

    provider = FakeProvider(busy_on_the_second_part)
    run_id = queue_run(connection, [document], Decimal(1), config=SMALL_WINDOW)

    (outcomes,) = work_until_run_ends(
        connection, database_url, s3_client, bucket, run_id, provider
    )

    assert outcomes == ["queued_again", "queued_again", "failed"]
    row = connection.execute(
        "SELECT status, failure_reason, parts FROM extractions"
    ).fetchone()
    assert row == ("failed", "part 2 of 3: error 503 on the last of 2 attempts", None)
    first_part_calls = [body for body in provider.requests if "not compete" in body]
    assert len(first_part_calls) == 1
    # Part 3 is never reached.
    assert not [body for body in provider.requests if "3. Beta may audit" in body]


def test_a_contract_that_fits_is_sent_whole_and_finds_its_answer_in_the_cache(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """Its request is the one a whole contract always had, so no call is made."""
    document, text = store_pdf(connection, s3_client, bucket, pdf_of_pages, PAGES)
    whole_request = build_request(CONFIG.model, CONFIG.prompt_version, text)
    answer = put_object(s3_client, bucket, response(json.dumps(empty_record)).content)
    add_cached_response(connection, request_sha256(whole_request), answer)
    provider = FakeProvider(lambda request: response("never asked"))
    run_id = queue_run(connection, [document], Decimal(0))

    (outcomes,) = work_until_run_ends(
        connection, database_url, s3_client, bucket, run_id, provider
    )

    assert outcomes == ["valid"]
    assert provider.requests == []
    row = connection.execute(
        "SELECT parts, from_cache, request_sha256 FROM extractions"
    ).fetchone()
    assert row == (1, True, request_sha256(whole_request))
