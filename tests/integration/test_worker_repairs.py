"""Tests for sending a record with an error back to the model, with a fake model."""

import json
from collections.abc import Callable
from decimal import Decimal
from typing import TYPE_CHECKING, Any
from uuid import UUID

import httpx2
import psycopg
import pytest
from opentelemetry.sdk.trace.export.in_memory_span_exporter import (
    InMemorySpanExporter,
)
from opentelemetry.trace import StatusCode
from worker_runs import (
    CONFIG,
    PRICES,
    FakeProvider,
    Handler,
    extraction_rows,
    finished_spans,
    parent_of,
    queue_run,
    response,
    run_status,
    store,
    stored_problems,
    texts_in,
    work_until_run_ends,
)

from docintel.extraction.budget import cost_bound
from docintel.extraction.prices import call_cost
from docintel.extraction.request import build_request
from docintel.storage.runs import resume_run

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client

ONE_CALL = call_cost(PRICES, 3000, 0, 900)

# Runs a worker on one contract, whose text is "Alpha", and returns the run and
# how each attempt at it ended.
type RunContract = Callable[..., tuple[UUID, list[str]]]


@pytest.fixture
def run_contract(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    pdf_of_pages: Callable[[list[str]], bytes],
) -> RunContract:
    """Runs the contract through a worker against the given model."""
    (document,) = store(connection, s3_client, bucket, pdf_of_pages, ["Alpha"])

    def run(
        provider: FakeProvider,
        ceiling: Decimal = Decimal(1),
        trace_contract_text: bool = False,
    ) -> tuple[UUID, list[str]]:
        run_id = queue_run(
            connection, [document], ceiling, trace_contract_text=trace_contract_text
        )
        (outcomes,) = work_until_run_ends(
            connection, database_url, s3_client, bucket, run_id, provider
        )
        return run_id, outcomes

    return run


def model(first: Handler, repair: Handler) -> FakeProvider:
    """A model that answers a first request and a repair each in its own way."""

    def answer(request: httpx2.Request) -> httpx2.Response:
        # A repair goes on from the first two messages.
        if len(json.loads(request.content)["messages"]) == 2:
            return first(request)
        return repair(request)

    return FakeProvider(answer)


def says(content: str) -> Handler:
    """Answers every request with the content."""
    return lambda request: response(content)


def refuses(status: int) -> Handler:
    """Answers every request with an error."""
    error = {"error": {"message": "cannot read Alpha"}}
    return lambda request: httpx2.Response(status, json=error)


@pytest.fixture
def quoting(empty_record: dict[str, Any]) -> Callable[[str], str]:
    """Writes a record, as the model does, with one clause that quotes the text."""

    def write(text: str) -> str:
        clause = {"evidence": [{"text": text}], "present": True}
        return json.dumps({**empty_record, "non_compete": clause})

    return write


def quotes_kept(connection: psycopg.Connection, run_id: UUID) -> Any:
    """The quotes of that clause in the record the contract ended with."""
    row = connection.execute(
        "SELECT record -> 'non_compete' -> 'evidence' FROM extractions"
        " WHERE run_id = %s",
        (run_id,),
    ).fetchone()
    assert row is not None
    return row[0]


def output_rows(connection: psycopg.Connection, run_id: UUID) -> list[Any]:
    """Each output of the run: kind, passed, from the cache or not, tokens, cost."""
    return connection.execute(
        "SELECT kind, passed, model_outputs.from_cache, model_outputs.input_tokens,"
        " model_outputs.output_tokens, model_outputs.cost_usd"
        " FROM model_outputs JOIN extractions ON extractions.id = extraction_id"
        " WHERE run_id = %s ORDER BY kind",
        (run_id,),
    ).fetchall()


def test_a_record_with_an_error_is_repaired_and_both_outputs_are_stored(
    connection: psycopg.Connection,
    run_contract: RunContract,
    quoting: Callable[[str], str],
) -> None:
    """The contract keeps the repaired record, and what both answers took."""
    provider = model(first=says(quoting("Beta")), repair=says(quoting("Alpha")))

    run_id, outcomes = run_contract(provider)

    assert outcomes == ["repaired"]
    assert len(provider.requests) == 2
    (row,) = extraction_rows(connection, run_id)
    assert row[1:8] == ("repaired", None, False, 6000, 1800, 2 * ONE_CALL, True)
    assert quotes_kept(connection, run_id) == [{"text": "Alpha", "page": 1}]
    assert output_rows(connection, run_id) == [
        ("first", False, False, 3000, 900, ONE_CALL),
        ("repair", True, False, 3000, 900, ONE_CALL),
    ]
    assert stored_problems(connection) == [
        ("first", "consistency", "fewer_than_two_parties", "parties", "warning"),
        ("first", "grounding", "quote_not_found", "non_compete", "error"),
        ("repair", "consistency", "fewer_than_two_parties", "parties", "warning"),
    ]
    hashes = connection.execute(
        "SELECT extractions.response_sha256 = model_outputs.response_sha256"
        " FROM extractions JOIN model_outputs ON extraction_id = extractions.id"
        " ORDER BY kind"
    ).fetchall()
    assert hashes == [(False,), (True,)]


def test_the_repair_goes_on_from_the_first_answer_with_its_errors(
    run_contract: RunContract, quoting: Callable[[str], str]
) -> None:
    """The contract is sent again, as a quote cannot be corrected without it."""
    provider = model(first=says(quoting("Beta")), repair=says(quoting("Alpha")))

    run_contract(provider)

    first, repair = (json.loads(body) for body in provider.requests)
    assert repair["messages"][:2] == first["messages"]
    assert repair["messages"][2] == {"role": "assistant", "content": quoting("Beta")}
    asked = repair["messages"][3]
    assert asked["role"] == "user"
    assert (
        '`non_compete`: This quote is not in the contract: "Beta"' in asked["content"]
    )
    # A warning is not an error to correct.
    assert "parties" not in asked["content"].split("Reply with")[0]
    assert repair["response_format"] == first["response_format"]


def test_a_repair_that_still_has_an_error_needs_review_and_is_the_one_kept(
    connection: psycopg.Connection,
    run_contract: RunContract,
    quoting: Callable[[str], str],
) -> None:
    """The model is asked once more, and no more than that."""
    provider = model(first=says(quoting("Beta")), repair=says(quoting("Gamma")))

    run_id, outcomes = run_contract(provider)

    assert outcomes == ["needs_review"]
    assert len(provider.requests) == 2
    assert quotes_kept(connection, run_id) == [{"text": "Gamma", "page": None}]
    assert [row[:2] for row in output_rows(connection, run_id)] == [
        ("first", False),
        ("repair", False),
    ]


def test_a_repair_that_does_not_load_leaves_the_first_record(
    connection: psycopg.Connection,
    run_contract: RunContract,
    quoting: Callable[[str], str],
) -> None:
    """A record with a wrong quote is more use to a reviewer than none."""
    provider = model(first=says(quoting("Beta")), repair=says("Sorry, I cannot."))

    run_id, outcomes = run_contract(provider)

    assert outcomes == ["needs_review"]
    assert quotes_kept(connection, run_id) == [{"text": "Beta", "page": None}]


def test_an_answer_that_does_not_load_is_repaired_too(
    connection: psycopg.Connection,
    run_contract: RunContract,
    quoting: Callable[[str], str],
) -> None:
    """The contract has the repair's record, where the first gave none."""
    provider = model(first=says('{"parties":'), repair=says(quoting("Alpha")))

    run_id, outcomes = run_contract(provider)

    assert outcomes == ["repaired"]
    assert quotes_kept(connection, run_id) == [{"text": "Alpha", "page": 1}]
    problems = stored_problems(connection)
    assert problems[0] == ("first", "structure", "json_invalid", None, "error")


@pytest.mark.parametrize("status", [503, 400])
def test_a_repair_that_gets_no_answer_leaves_the_first_output(
    connection: psycopg.Connection,
    run_contract: RunContract,
    quoting: Callable[[str], str],
    status: int,
) -> None:
    """The paid answer is kept, and the failure is noted as a problem of the repair."""
    provider = model(first=says(quoting("Beta")), repair=refuses(status))

    run_id, outcomes = run_contract(provider)

    assert outcomes == ["needs_review"]
    assert quotes_kept(connection, run_id) == [{"text": "Beta", "page": None}]
    assert [row[0] for row in output_rows(connection, run_id)] == ["first"]
    assert stored_problems(connection)[-1] == (
        "first",
        "repair",
        "no_answer",
        None,
        "error",
    )
    states = connection.execute("SELECT state, attempt FROM jobs").fetchall()
    assert states == [("succeeded", 1)]


def test_a_repair_the_ceiling_cannot_cover_stops_the_run_and_the_first_is_kept_paid(
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    run_contract: RunContract,
    quoting: Callable[[str], str],
) -> None:
    """Carried on, the first answer is found again and only the repair is paid."""
    provider = model(first=says(quoting("Beta")), repair=says(quoting("Alpha")))
    # Enough for the first call. What it really costs is then spent, so what is
    # left is short of the most the repair could cost. The run's row keeps six
    # decimals of the ceiling, so it is raised by the last of them.
    first_call = cost_bound(PRICES, build_request(CONFIG.model, 1, ("Alpha",)))
    ceiling = first_call + Decimal("0.000001")

    run_id, outcomes = run_contract(provider, ceiling=ceiling)

    assert outcomes == ["stopped"]
    assert run_status(connection, run_id) == "stopped"
    assert extraction_rows(connection, run_id) == []
    assert len(provider.requests) == 1

    resume_run(connection, run_id, Decimal(1))
    work_until_run_ends(connection, database_url, s3_client, bucket, run_id, provider)

    assert len(provider.requests) == 2
    assert [row[:3] for row in output_rows(connection, run_id)] == [
        ("first", False, True),
        ("repair", True, False),
    ]
    (row,) = extraction_rows(connection, run_id)
    # Something was paid, so the contract as a whole is not from the cache.
    assert row[1:4] == ("repaired", None, False)


def test_a_run_done_again_repairs_from_the_cache_and_pays_nothing(
    connection: psycopg.Connection,
    run_contract: RunContract,
    quoting: Callable[[str], str],
) -> None:
    """With a ceiling of zero the replay ends the same, with no call made."""
    run_contract(model(first=says(quoting("Beta")), repair=says(quoting("Alpha"))))
    replay = model(first=says("never asked"), repair=says("never asked"))

    run_id, outcomes = run_contract(replay, ceiling=Decimal(0))

    assert outcomes == ["repaired"]
    assert replay.requests == []
    assert quotes_kept(connection, run_id) == [{"text": "Alpha", "page": 1}]
    (row,) = extraction_rows(connection, run_id)
    assert row[3] is True
    assert [row[2] for row in output_rows(connection, run_id)] == [True, True]


def test_a_record_without_errors_makes_exactly_one_call(
    connection: psycopg.Connection,
    run_contract: RunContract,
    quoting: Callable[[str], str],
) -> None:
    """Its warning, that it names no party, is stored and not worth a second call."""
    provider = model(first=says(quoting("Alpha")), repair=says("never asked"))

    _, outcomes = run_contract(provider)

    assert outcomes == ["valid"]
    assert len(provider.requests) == 1
    assert stored_problems(connection) == [
        ("first", "consistency", "fewer_than_two_parties", "parties", "warning")
    ]


def test_the_repair_has_a_span_with_a_call_and_checks_of_its_own_and_no_text(
    run_contract: RunContract,
    quoting: Callable[[str], str],
    spans: InMemorySpanExporter,
) -> None:
    """The second round hangs from the repair, as the first does from the contract."""
    provider = model(first=says(quoting("Beta")), repair=says(quoting("Alpha")))

    run_contract(provider)

    by_name = finished_spans(spans)
    (contract,) = by_name["contract"]
    (repair,) = by_name["repair"]
    assert parent_of(repair) == contract.context.span_id
    for name in [
        "extract",
        "check structure",
        "check consistency",
        "check grounding",
    ]:
        first_span, repair_span = by_name[name]
        assert parent_of(first_span) == contract.context.span_id
        assert parent_of(repair_span) == repair.context.span_id
    for extract, call in zip(by_name["extract"], by_name["model call"], strict=True):
        assert parent_of(call) == extract.context.span_id
    for text in texts_in(by_name):
        assert "Alpha" not in text
        assert "Beta" not in text


def test_a_run_that_asks_for_it_sends_the_repairs_request_and_answer(
    run_contract: RunContract,
    quoting: Callable[[str], str],
    spans: InMemorySpanExporter,
) -> None:
    """They are on the repair's own extraction, with the errors in the request."""
    provider = model(first=says(quoting("Beta")), repair=says(quoting("Alpha")))

    run_contract(provider, trace_contract_text=True)

    _, extract = finished_spans(spans)["extract"]
    assert extract.attributes is not None
    sent = str(extract.attributes["input.value"])
    assert "This quote is not in the contract" in sent
    assert extract.attributes["output.value"] == quoting("Alpha")


def test_a_repair_with_no_answer_marks_its_span_and_quotes_nothing(
    run_contract: RunContract,
    quoting: Callable[[str], str],
    spans: InMemorySpanExporter,
) -> None:
    """The contract ended well enough to be stored, so only the repair is an error."""
    provider = model(first=says(quoting("Beta")), repair=refuses(503))

    run_contract(provider)

    by_name = finished_spans(spans)
    (repair,) = by_name["repair"]
    assert repair.status.status_code == StatusCode.ERROR
    assert "Alpha" not in (repair.status.description or "")
    (contract,) = by_name["contract"]
    assert contract.status.status_code == StatusCode.UNSET
