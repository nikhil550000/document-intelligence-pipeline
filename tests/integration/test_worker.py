"""Tests for workers taking a run's contracts from the queue, with a fake model."""

import io
import json
import logging
import sys
import threading
import time
from collections.abc import Callable, Iterator
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import httpx2
import psycopg
import pytest
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace.export.in_memory_span_exporter import (
    InMemorySpanExporter,
)
from opentelemetry.trace import StatusCode, format_trace_id
from worker_runs import (
    CODE,
    CONFIG,
    CONFIG_AS_READ,
    PRICES,
    FakeProvider,
    extraction_rows,
    finished_spans,
    parent_of,
    queue_run,
    response,
    run_status,
    start_worker,
    store,
    stored_problems,
    texts_in,
    work_until_run_ends,
)

from docintel import telemetry, worker
from docintel.extraction.budget import cost_bound
from docintel.extraction.prices import call_cost
from docintel.extraction.request import build_request
from docintel.storage import jobs
from docintel.storage.jobs import claim_job
from docintel.storage.objects import get_object
from docintel.storage.runs import (
    add_cached_response,
    find_cached_response,
    resume_run,
)

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client


def test_a_worker_stores_each_record_with_its_values_and_completes_the_run(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """Every contract ends with a record, 41 field values and its cost."""
    documents = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha", "Beta"])

    def quote_the_contract(request: httpx2.Request) -> httpx2.Response:
        word = "Alpha" if "Alpha" in request.content.decode() else "Beta"
        empty_record["non_compete"] = {"evidence": [{"text": word}], "present": True}
        return response(json.dumps(empty_record))

    provider = FakeProvider(quote_the_contract)
    run_id = queue_run(connection, documents, Decimal(1))

    (outcomes,) = work_until_run_ends(
        connection, database_url, s3_client, bucket, run_id, provider
    )

    assert outcomes == ["valid", "valid"]
    assert len(provider.requests) == 2
    cost = call_cost(PRICES, 3000, 0, 900)
    for row in extraction_rows(connection, run_id):
        assert row[1:8] == ("valid", None, False, 3000, 900, cost, True)
        stored = json.loads(get_object(s3_client, bucket, row[8]))
        assert stored["usage"]["completion_tokens"] == 900
    values = connection.execute(
        "SELECT count(*), count(*) FILTER (WHERE present) FROM field_values"
    ).fetchone()
    assert values == (82, 2)
    outputs = connection.execute(
        "SELECT kind, passed, output.record = extraction.record,"
        " output.response_sha256 = extraction.response_sha256,"
        " output.input_tokens, output.output_tokens, output.cost_usd"
        " FROM model_outputs output"
        " JOIN extractions extraction ON extraction.id = output.extraction_id"
    ).fetchall()
    assert outputs == [("first", True, True, True, 3000, 900, cost)] * 2
    quotes = connection.execute(
        "SELECT evidence FROM field_values WHERE field_name = 'non_compete'"
        " ORDER BY extraction_id"
    ).fetchall()
    assert quotes == [
        ([{"text": "Alpha", "page": 1}],),
        ([{"text": "Beta", "page": 1}],),
    ]
    run = connection.execute(
        "SELECT status, stop_reason, finished_at IS NOT NULL FROM runs"
    ).fetchone()
    assert run == ("complete", None, True)
    states = connection.execute("SELECT state, attempt FROM jobs").fetchall()
    assert states == [("succeeded", 1), ("succeeded", 1)]


def test_a_second_run_takes_every_answer_from_the_cache_and_spends_nothing(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """With a ceiling of zero the replay still completes, with no call made."""
    documents = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha", "Beta"])
    first = FakeProvider(lambda request: response(json.dumps(empty_record)))
    first_run = queue_run(connection, documents, Decimal(1))
    work_until_run_ends(connection, database_url, s3_client, bucket, first_run, first)

    replay = FakeProvider(lambda request: response("never asked"))
    run_id = queue_run(connection, documents, Decimal(0))
    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, replay)

    assert run_status(connection, run_id) == "complete"
    assert replay.requests == []
    for row in extraction_rows(connection, run_id):
        assert row[1:4] == ("valid", None, True)


def test_an_answer_is_paid_for_once_also_when_its_worker_lost_the_contract(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The first attempt stores nothing, and the second still finds its answer."""
    monkeypatch.setattr(jobs, "WAITS_BETWEEN_ATTEMPTS", (timedelta(0), timedelta(0)))
    documents = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha"])

    def answer_after_the_job_was_given_up(request: httpx2.Request) -> httpx2.Response:
        with psycopg.connect(database_url, autocommit=True) as other:
            other.execute(
                "UPDATE jobs SET taken_at = now() - interval '1 hour',"
                " taken_until = now() - interval '1 minute'"
            )
            jobs.give_up_abandoned(other)
        return response(json.dumps(empty_record))

    provider = FakeProvider(answer_after_the_job_was_given_up)
    run_id = queue_run(connection, documents, Decimal(1))
    (outcomes,) = work_until_run_ends(
        connection, database_url, s3_client, bucket, run_id, provider
    )

    assert outcomes == ["lost", "valid"]
    assert len(provider.requests) == 1


def test_of_two_answers_to_one_request_the_first_is_kept(
    connection: psycopg.Connection,
) -> None:
    """Two workers can send the same request at once, for two runs of a contract."""
    add_cached_response(connection, "1" * 64, "a" * 64)
    add_cached_response(connection, "1" * 64, "b" * 64)

    assert find_cached_response(connection, "1" * 64) == "a" * 64


def test_a_contract_whose_calls_keep_failing_is_stored_failed_after_its_last_attempt(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Each of the job's attempts calls the model; the run goes on and completes."""
    monkeypatch.setattr(jobs, "WAITS_BETWEEN_ATTEMPTS", (timedelta(0), timedelta(0)))
    documents = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha", "Beta"])

    def handler(request: httpx2.Request) -> httpx2.Response:
        if "Alpha" in request.content.decode():
            return httpx2.Response(503, json={"error": {"message": "busy"}})
        return response(json.dumps(empty_record))

    provider = FakeProvider(handler)
    run_id = queue_run(connection, documents, Decimal(1))
    (outcomes,) = work_until_run_ends(
        connection, database_url, s3_client, bucket, run_id, provider
    )

    assert sorted(outcomes) == ["failed", "queued_again", "queued_again", "valid"]
    alpha_calls = [body for body in provider.requests if "Alpha" in body]
    # Two calls in each of the job's three attempts.
    assert len(alpha_calls) == 2 * jobs.MAX_ATTEMPTS
    alpha, beta = extraction_rows(connection, run_id)
    assert alpha[1:9] == (
        "failed",
        "error 503 on the last of 2 attempts",
        False,
        0,
        0,
        0,
        False,
        None,
    )
    assert beta[1] == "valid"
    assert run_status(connection, run_id) == "complete"


def test_output_that_does_not_load_is_kept_with_its_problems_for_review(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """A cut-off answer has no record, but its response and problems are stored."""
    documents = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha"])
    half = json.dumps(empty_record)[:500]
    provider = FakeProvider(lambda request: response(half, finish_reason="length"))
    run_id = queue_run(connection, documents, Decimal(1))

    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, provider)

    (row,) = extraction_rows(connection, run_id)
    assert row[1:4] == ("needs_review", None, False)
    assert row[7] is False
    stored = json.loads(get_object(s3_client, bucket, row[8]))
    assert stored["choices"][0]["message"]["content"] == half
    # The repair was cut off the same way.
    assert stored_problems(connection) == [
        ("first", "structure", "cut_off", None, "error"),
        ("first", "structure", "json_invalid", None, "error"),
        ("repair", "structure", "cut_off", None, "error"),
        ("repair", "structure", "json_invalid", None, "error"),
    ]
    assert connection.execute("SELECT count(*) FROM field_values").fetchone() == (0,)


def test_a_record_with_an_error_is_kept_for_review_with_every_problem(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """Problems of two layers, a warning among them, and the record is still stored."""
    documents = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha"])
    empty_record["insurance"] = {"evidence": [], "present": True}
    empty_record["non_compete"] = {"evidence": [{"text": "Beta"}], "present": True}
    provider = FakeProvider(lambda request: response(json.dumps(empty_record)))
    run_id = queue_run(connection, documents, Decimal(1))

    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, provider)

    (row,) = extraction_rows(connection, run_id)
    assert row[1] == "needs_review"
    assert row[7] is True
    expected = []
    # The repair gives the same record, so it has the same problems.
    for output in ["first", "repair"]:
        expected += [
            (output, "consistency", "clause_without_quote", "insurance", "error"),
            (output, "consistency", "fewer_than_two_parties", "parties", "warning"),
            (output, "grounding", "quote_not_found", "non_compete", "error"),
        ]
    assert stored_problems(connection) == expected


def test_warnings_alone_leave_a_record_valid(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """A record that names no party is unusual, and is stored with the warning."""
    documents = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha"])
    provider = FakeProvider(lambda request: response(json.dumps(empty_record)))
    run_id = queue_run(connection, documents, Decimal(1))

    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, provider)

    (row,) = extraction_rows(connection, run_id)
    assert row[1] == "valid"
    assert stored_problems(connection) == [
        ("first", "consistency", "fewer_than_two_parties", "parties", "warning")
    ]


def test_a_run_stopped_by_its_ceiling_goes_on_once_the_ceiling_is_raised(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """Enough for one contract: the run stops, and after raising only Beta is called."""
    documents = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha", "Beta"])
    one_attempt = cost_bound(PRICES, build_request(CONFIG.model, 1, ("Alpha",)))
    # After Alpha only its real cost stays spent, so this leaves just short of
    # the most Beta's call could cost.
    ceiling = one_attempt + call_cost(PRICES, 3000, 0, 900) - Decimal("0.000001")
    provider = FakeProvider(lambda request: response(json.dumps(empty_record)))
    run_id = queue_run(connection, documents, ceiling)

    (outcomes,) = work_until_run_ends(
        connection, database_url, s3_client, bucket, run_id, provider
    )

    assert outcomes == ["valid", "stopped"]
    assert len(provider.requests) == 1
    run = connection.execute("SELECT status, stop_reason FROM runs").fetchone()
    assert run is not None
    assert run[0] == "stopped"
    assert run[1].startswith("the ceiling was reached: the next attempt could cost")
    # Beta is waiting with its attempt given back, and no worker takes it.
    waiting = connection.execute(
        "SELECT state, attempt FROM jobs WHERE state <> 'succeeded'"
    ).fetchall()
    assert waiting == [("queued", 0)]
    assert claim_job(connection, worker.LEASE, CODE) is None

    resume_run(connection, run_id, Decimal(1))
    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, provider)

    assert run_status(connection, run_id) == "complete"
    assert len(provider.requests) == 2
    assert "Beta" in provider.requests[1]
    assert [row[1] for row in extraction_rows(connection, run_id)] == [
        "valid",
        "valid",
    ]


def test_two_workers_share_a_run_and_each_contract_is_extracted_once(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """Twenty contracts, two workers: twenty calls, each to a different contract."""
    words = [f"Contract{number}" for number in range(20)]
    documents = store(connection, s3_client, bucket, pdf_of_pages, words)

    def slow_answer(request: httpx2.Request) -> httpx2.Response:
        # Long enough that both workers are busy at once.
        time.sleep(0.02)
        return response(json.dumps(empty_record))

    provider = FakeProvider(slow_answer)
    run_id = queue_run(connection, documents, Decimal(1))

    first, second = work_until_run_ends(
        connection, database_url, s3_client, bucket, run_id, provider, workers=2
    )

    assert run_status(connection, run_id) == "complete"
    assert len(provider.requests) == 20
    assert len(set(provider.requests)) == 20
    assert first
    assert second
    assert len(first) + len(second) == 20
    assert len(extraction_rows(connection, run_id)) == 20
    starts = connection.execute(
        "SELECT count(*), count(DISTINCT job_id) FROM audit_events"
        " WHERE event = 'started'"
    ).fetchone()
    assert starts == (20, 20)


def test_a_worker_told_to_stop_finishes_the_contract_it_holds(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """The stop comes mid-call: that contract is stored, the next is left queued."""
    documents = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha", "Beta"])
    stop = threading.Event()

    def answer_after_stop(request: httpx2.Request) -> httpx2.Response:
        stop.set()
        return response(json.dumps(empty_record))

    provider = FakeProvider(answer_after_stop)
    queue_run(connection, documents, Decimal(1))
    outcomes: list[str] = []

    thread = start_worker(database_url, s3_client, bucket, provider, stop, outcomes)
    thread.join(timeout=30)

    assert not thread.is_alive()
    assert outcomes == ["valid"]
    states = connection.execute(
        "SELECT documents.file_name, state FROM jobs"
        " JOIN documents ON documents.id = jobs.document_id ORDER BY 1"
    ).fetchall()
    assert states == [("Alpha.pdf", "succeeded"), ("Beta.pdf", "queued")]


def test_the_heartbeat_keeps_a_slow_contract_from_a_second_worker(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A call three times the lease long is not given up while its worker lives."""
    monkeypatch.setattr(worker, "LEASE", timedelta(seconds=1))
    monkeypatch.setattr(worker, "HEARTBEAT_SECONDS", 0.2)
    monkeypatch.setattr(worker, "IDLE_SECONDS", 0.1)
    documents = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha"])

    def slow_answer(request: httpx2.Request) -> httpx2.Response:
        time.sleep(3)
        return response(json.dumps(empty_record))

    provider = FakeProvider(slow_answer)
    run_id = queue_run(connection, documents, Decimal(1))

    first, second = work_until_run_ends(
        connection, database_url, s3_client, bucket, run_id, provider, workers=2
    )

    assert len(provider.requests) == 1
    assert sorted(first + second) == ["valid"]
    events = connection.execute(
        "SELECT event, attempt FROM audit_events ORDER BY id"
    ).fetchall()
    assert events == [("queued", 0), ("started", 1), ("succeeded", 1)]


def test_a_contract_leaves_one_trace_with_a_span_for_each_step(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
    spans: InMemorySpanExporter,
) -> None:
    """The steps hang from the contract, the call from the extraction; no text."""
    empty_record["non_compete"] = {"evidence": [{"text": "Alpha"}], "present": True}
    (document,) = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha"])
    provider = FakeProvider(lambda request: response(json.dumps(empty_record)))
    run_id = queue_run(connection, [document], Decimal(1))

    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, provider)

    by_name = finished_spans(spans)
    assert sorted(by_name) == [
        "check consistency",
        "check grounding",
        "check structure",
        "contract",
        "extract",
        "model call",
        "read text",
        "store",
    ]
    for spans_of_name in by_name.values():
        assert len(spans_of_name) == 1
    (contract,) = by_name["contract"]
    (extract,) = by_name["extract"]
    assert parent_of(contract) is None
    for name in by_name:
        if name not in ["contract", "model call"]:
            assert parent_of(by_name[name][0]) == contract.context.span_id
    assert parent_of(by_name["model call"][0]) == extract.context.span_id
    trace_ids = set()
    for spans_of_name in by_name.values():
        trace_ids.add(spans_of_name[0].context.trace_id)
    assert len(trace_ids) == 1

    job = connection.execute("SELECT id FROM jobs").fetchone()
    assert job is not None
    assert contract.attributes == {
        "openinference.span.kind": "CHAIN",
        "docintel.run_id": str(run_id),
        "docintel.job_id": str(job[0]),
        "docintel.attempt": 1,
        "docintel.document_id": str(document),
        "docintel.outcome": "valid",
    }
    cost = float(call_cost(PRICES, 3000, 0, 900))
    assert extract.attributes is not None
    assert extract.attributes["llm.token_count.prompt"] == 3000
    assert extract.attributes["llm.token_count.completion"] == 900
    assert extract.attributes["llm.token_count.total"] == 3900
    assert extract.attributes["llm.cost.total"] == cost
    assert extract.attributes["docintel.cost.paid_usd"] == cost
    assert extract.attributes["docintel.from_cache"] is False
    for text in texts_in(by_name):
        assert "Alpha" not in text


def test_each_check_has_its_problems_on_its_span_and_quotes_nothing(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
    spans: InMemorySpanExporter,
) -> None:
    """A problem is named by its field and rule, as its message can hold a quote."""
    documents = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha"])
    empty_record["non_compete"] = {"evidence": [{"text": "Beta"}], "present": True}
    provider = FakeProvider(lambda request: response(json.dumps(empty_record)))
    run_id = queue_run(connection, documents, Decimal(1))

    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, provider)

    by_name = finished_spans(spans)
    problems = {}
    for name in ["check structure", "check consistency", "check grounding"]:
        first_round = by_name[name][0]
        assert first_round.attributes is not None
        problems[name] = first_round.attributes["docintel.problems"]
    assert problems == {
        "check structure": (),
        "check consistency": ("parties: fewer_than_two_parties",),
        "check grounding": ("non_compete: quote_not_found",),
    }
    for text in texts_in(by_name):
        assert "Beta" not in text


def test_a_run_that_asks_for_it_sends_the_request_and_the_answer(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
    spans: InMemorySpanExporter,
) -> None:
    """The extraction carries the contract's text in the request, and the answer."""
    documents = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha"])
    answer = json.dumps(empty_record)
    provider = FakeProvider(lambda request: response(answer))
    run_id = queue_run(connection, documents, Decimal(1), trace_contract_text=True)

    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, provider)

    (extract,) = finished_spans(spans)["extract"]
    assert extract.attributes is not None
    assert "Alpha" in str(extract.attributes["input.value"])
    assert extract.attributes["output.value"] == answer


def test_each_attempt_at_the_model_has_its_own_span(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
    spans: InMemorySpanExporter,
) -> None:
    """Two server errors, then an answer: three spans, the failures marked."""
    documents = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha"])
    answers = [
        httpx2.Response(503, json={"error": {"message": "busy"}}),
        httpx2.Response(503, json={"error": {"message": "busy"}}),
        response(json.dumps(empty_record)),
    ]
    provider = FakeProvider(lambda request: answers.pop(0))
    three_attempts = {
        **CONFIG_AS_READ,
        "retries": {"timeout_seconds": 300, "max_attempts": 3, "first_wait_seconds": 0},
    }
    run_id = queue_run(connection, documents, Decimal(1), config=three_attempts)

    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, provider)

    calls = finished_spans(spans)["model call"]
    outcomes = []
    statuses = []
    for call in calls:
        assert call.attributes is not None
        outcomes.append(call.attributes["docintel.outcome"])
        statuses.append(call.status.status_code)
    assert outcomes == ["error 503", "error 503", "answered"]
    assert statuses == [StatusCode.ERROR, StatusCode.ERROR, StatusCode.UNSET]
    first = calls[0].attributes
    assert first is not None
    # The provider may have done the work, so the attempt stays counted.
    assert first["docintel.cost.settled_usd"] == first["docintel.cost.reserved_usd"]


def test_an_answer_from_the_cache_shows_its_price_and_that_nothing_was_paid(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
    spans: InMemorySpanExporter,
) -> None:
    """The replay's extraction has the answer's list price, no call, and $0 paid."""
    documents = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha"])
    first = FakeProvider(lambda request: response(json.dumps(empty_record)))
    first_run = queue_run(connection, documents, Decimal(1))
    work_until_run_ends(connection, database_url, s3_client, bucket, first_run, first)
    spans.clear()

    replay = FakeProvider(lambda request: response("never asked"))
    run_id = queue_run(connection, documents, Decimal(0))
    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, replay)

    by_name = finished_spans(spans)
    assert "model call" not in by_name
    (extract,) = by_name["extract"]
    assert extract.attributes is not None
    assert extract.attributes["docintel.from_cache"] is True
    assert extract.attributes["llm.cost.total"] == float(
        call_cost(PRICES, 3000, 0, 900)
    )
    assert extract.attributes["docintel.cost.paid_usd"] == 0


def test_each_failed_attempt_at_a_job_is_a_trace_marked_with_its_reason(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    pdf_of_pages: Callable[[list[str]], bytes],
    spans: InMemorySpanExporter,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Three attempts, three traces of the same job, each an error with the reason."""
    monkeypatch.setattr(jobs, "WAITS_BETWEEN_ATTEMPTS", (timedelta(0), timedelta(0)))
    documents = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha"])
    provider = FakeProvider(
        lambda request: httpx2.Response(503, json={"error": {"message": "busy"}})
    )
    run_id = queue_run(connection, documents, Decimal(1))

    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, provider)

    contracts = finished_spans(spans)["contract"]
    trace_ids = set()
    job_ids = set()
    attempts = []
    for contract in contracts:
        assert contract.attributes is not None
        trace_ids.add(contract.context.trace_id)
        job_ids.add(contract.attributes["docintel.job_id"])
        attempts.append(contract.attributes["docintel.attempt"])
        assert contract.status.status_code == StatusCode.ERROR
        assert contract.status.description == "error 503 on the last of 2 attempts"
    assert attempts == [1, 2, 3]
    assert len(trace_ids) == 3
    assert len(job_ids) == 1


def test_a_tracing_endpoint_that_refuses_everything_leaves_the_job_done(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
    spans: InMemorySpanExporter,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Every span goes to an address where nothing listens; the contract is stored."""
    nobody_listening = OTLPSpanExporter(
        endpoint="http://127.0.0.1:9/v1/traces", timeout=1
    )
    monkeypatch.setattr(spans, "export", nobody_listening.export)
    documents = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha"])
    provider = FakeProvider(lambda request: response(json.dumps(empty_record)))
    run_id = queue_run(connection, documents, Decimal(1))

    (outcomes,) = work_until_run_ends(
        connection, database_url, s3_client, bucket, run_id, provider
    )

    assert outcomes == ["valid"]
    assert run_status(connection, run_id) == "complete"
    assert spans.get_finished_spans() == ()


@pytest.fixture
def worker_log(monkeypatch: pytest.MonkeyPatch) -> Iterator[io.StringIO]:
    """Logs as a worker does, to a standard output of its own that the test reads."""
    standard_output = io.StringIO()
    monkeypatch.setattr(sys, "stdout", standard_output)
    root = logging.getLogger()
    handlers_before = list(root.handlers)
    level_before = root.level
    telemetry.log_as_json()
    yield standard_output
    for handler in list(root.handlers):
        if handler not in handlers_before:
            root.removeHandler(handler)
    root.setLevel(level_before)
    logging.getLogger("docintel").setLevel(logging.NOTSET)


def test_each_attempt_at_a_job_logs_a_json_line_that_leads_to_its_trace(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
    spans: InMemorySpanExporter,
    worker_log: io.StringIO,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A line for each attempt, with its ids; no text, even when traces carry it."""
    monkeypatch.setattr(jobs, "WAITS_BETWEEN_ATTEMPTS", (timedelta(0), timedelta(0)))
    empty_record["non_compete"] = {"evidence": [{"text": "Alpha"}], "present": True}
    documents = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha", "Bravo"])

    def answer(request: httpx2.Request) -> httpx2.Response:
        if "Bravo" in request.content.decode():
            # Some providers quote the request when they refuse it.
            refusal = {"error": {"message": "cannot read Bravo"}}
            return httpx2.Response(400, json=refusal)
        return response(json.dumps(empty_record))

    provider = FakeProvider(answer)
    run_id = queue_run(connection, documents, Decimal(1), trace_contract_text=True)

    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, provider)

    contracts = {}
    for span in finished_spans(spans)["contract"]:
        assert span.attributes is not None
        job_and_attempt = (
            span.attributes["docintel.job_id"],
            span.attributes["docintel.attempt"],
        )
        contracts[job_and_attempt] = span
    endings = []
    for text in worker_log.getvalue().splitlines():
        assert "Alpha" not in text
        assert "Bravo" not in text
        line = json.loads(text)
        contract = contracts[(line["job_id"], line["attempt"])]
        assert contract.attributes is not None
        assert line["run_id"] == str(run_id)
        assert line["document_id"] == contract.attributes["docintel.document_id"]
        assert line["trace_id"] == format_trace_id(contract.context.trace_id)
        endings.append((line["level"], line["message"]))
    assert len(endings) == len(contracts) == 4
    assert sorted(endings) == [
        ("ERROR", "Attempt ended: failed."),
        ("INFO", "Attempt ended: valid."),
        ("WARNING", "Attempt ended: queued_again."),
        ("WARNING", "Attempt ended: queued_again."),
    ]
