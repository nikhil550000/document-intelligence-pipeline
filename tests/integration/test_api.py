"""Tests for the API against the local Postgres, object store and Redis."""

import csv
import hashlib
import io
import json
import logging
import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Any

import httpx2
import psycopg
import pytest
import redis
from fastapi.testclient import TestClient
from pydantic import SecretStr
from worker_runs import (
    CODE,
    FakeProvider,
    open_service_run,
    response,
    work_until_jobs_end,
)

from docintel.api.app import make_app
from docintel.config import Settings
from docintel.importing import count_submissions, import_folder
from docintel.parsing.pdfium import PARSER_NAME
from docintel.pipeline import store_contract
from docintel.storage.clients import add_client, create_key, revoke_key
from docintel.storage.jobs import claim_job, mark_failed, mark_succeeded
from docintel.storage.runs import close_service_run
from docintel.telemetry import JsonFormatter

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client

type Headers = dict[str, str]


@contextmanager
def api_with(settings: Settings, **changes: Any) -> Iterator[TestClient]:
    """The API on the settings, with these changed, started and then stopped."""
    with TestClient(make_app(settings.model_copy(update=changes))) as client:
        yield client


@pytest.fixture
def api(
    settings: Settings, database_url: str, connection: psycopg.Connection, bucket: str
) -> Iterator[TestClient]:
    """The API on this test's database and bucket, once Redis has answered."""
    try:
        redis.Redis.from_url(settings.redis_url).ping()
    except redis.RedisError:
        pytest.skip("Redis cannot be reached. Start it: docker compose up -d redis")
    with api_with(
        settings, database_url=SecretStr(database_url), s3_bucket=bucket
    ) as client:
        yield client


def headers_of(
    connection: psycopg.Connection,
    name: str,
    requests_per_minute: int = 60,
    uploads_per_day: int = 100,
) -> Headers:
    """Adds a client with a key, and returns the headers that send the key."""
    client_id = add_client(connection, name, requests_per_minute, uploads_per_day)
    return {"Authorization": f"Bearer {create_key(connection, client_id)}"}


def upload(
    api: TestClient,
    headers: Headers,
    pdf: bytes,
    force: bool = False,
    file_name: str = "contract.pdf",
) -> httpx2.Response:
    """Sends a file as a client's upload."""
    params = {}
    if force:
        params["force"] = "true"
    return api.post(
        "/v1/documents",
        headers=headers,
        files={"file": (file_name, pdf, "application/pdf")},
        params=params,
    )


def count_rows(connection: psycopg.Connection, table: str) -> int:
    """How many rows the table has."""
    row = connection.execute(f"SELECT count(*) FROM {table}").fetchone()
    assert row is not None
    count: int = row[0]
    return count


def answers_by_word(records: dict[str, dict[str, Any]]) -> FakeProvider:
    """A model that answers each contract with the record of the word in it."""

    def answer(request: httpx2.Request) -> httpx2.Response:
        body = request.content.decode()
        for word, record in records.items():
            if word in body:
                return response(json.dumps(record))
        raise AssertionError("a request for a contract with no known word")

    return FakeProvider(answer)


def test_a_request_without_a_key_in_use_is_refused(
    api: TestClient, connection: psycopg.Connection
) -> None:
    """No key, a wrong one or a revoked one: 401. The health checks need none."""
    headers = headers_of(connection, "firm-a")
    key = headers["Authorization"].removeprefix("Bearer ")
    assert api.get("/v1/documents", headers=headers).status_code == 200

    missing = api.get("/v1/documents")
    wrong = api.get("/v1/documents", headers={"Authorization": f"Bearer {key}x"})
    revoke_key(connection, key.split("_")[1])
    revoked = api.get("/v1/documents", headers=headers)

    for refused in [missing, wrong, revoked]:
        assert refused.status_code == 401
        assert refused.headers["WWW-Authenticate"] == "Bearer"
    assert api.get("/healthz").json() == {"status": "ok"}
    ready = api.get("/readyz")
    assert ready.status_code == 200
    assert ready.json() == {"database": "ok", "object_storage": "ok"}


def test_readyz_names_what_cannot_be_reached(
    settings: Settings, database_url: str, connection: psycopg.Connection
) -> None:
    """A missing bucket makes the API not ready, while the process still runs."""
    with api_with(
        settings, database_url=SecretStr(database_url), s3_bucket="no-such-bucket"
    ) as api:
        ready = api.get("/readyz")
        assert api.get("/healthz").status_code == 200

    assert ready.status_code == 503
    assert ready.json() == {"database": "ok", "object_storage": "unreachable"}


def test_an_upload_is_queued_at_once_and_only_its_client_sees_it(
    api: TestClient,
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """The answer comes before any worker runs; another client gets 404."""
    open_service_run(connection)
    firm_a = headers_of(connection, "firm-a")
    firm_b = headers_of(connection, "firm-b")

    uploaded = upload(api, firm_a, pdf_of_pages(["Zephyrcorp shall not compete."]))

    assert uploaded.status_code == 202
    document = uploaded.json()
    assert document["state"] == "queued"
    assert document["record"] is None
    assert uploaded.headers["Location"] == f"/v1/documents/{document['id']}"
    other = api.get(f"/v1/documents/{document['id']}", headers=firm_b)
    unknown = api.get(f"/v1/documents/{uuid.uuid4()}", headers=firm_b)
    assert other.status_code == 404
    assert other.json() == unknown.json()

    empty_record["non_compete"] = {
        "evidence": [{"text": "Zephyrcorp shall not compete."}],
        "present": True,
    }
    provider = FakeProvider(lambda request: response(json.dumps(empty_record)))
    work_until_jobs_end(connection, database_url, s3_client, bucket, provider)

    answered = api.get(f"/v1/documents/{document['id']}", headers=firm_a).json()
    assert answered["state"] == "succeeded"
    assert answered["status"] == "valid"
    assert answered["record"]["non_compete"]["present"] is True
    assert answered["flagged"] == []
    assert api.get("/v1/documents", headers=firm_b).json()["documents"] == []
    assert api.get("/v1/analytics/clauses", headers=firm_b).json()["contracts"] == 0
    assert api.get(f"/v1/documents/{document['id']}", headers=firm_b).status_code == 404


def test_the_same_file_again_gives_what_is_stored_unless_forced(
    api: TestClient,
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """Force queues a new job once the open run has none for the file.

    The run that answered it already would give the same answer from its cache.
    """
    open_service_run(connection)
    firm_a = headers_of(connection, "firm-a")
    pdf = pdf_of_pages(["Zephyrcorp"])
    first = upload(api, firm_a, pdf).json()
    provider = FakeProvider(lambda request: response(json.dumps(empty_record)))
    work_until_jobs_end(connection, database_url, s3_client, bucket, provider)

    again = upload(api, firm_a, pdf)
    forced_in_the_same_run = upload(api, firm_a, pdf, force=True)

    assert again.status_code == 200
    assert again.json()["id"] == first["id"]
    assert again.json()["status"] == "valid"
    assert again.json()["record"] is not None
    assert forced_in_the_same_run.status_code == 200
    assert count_rows(connection, "jobs") == 1

    close_service_run(connection)
    open_service_run(connection)
    again_in_a_new_run = upload(api, firm_a, pdf)
    forced = upload(api, firm_a, pdf, force=True)

    assert again_in_a_new_run.status_code == 200
    assert again_in_a_new_run.json()["status"] == "valid"
    assert forced.status_code == 202
    assert forced.json()["id"] == first["id"]
    assert forced.json()["state"] == "queued"
    assert count_rows(connection, "jobs") == 2
    assert count_rows(connection, "documents") == 1

    other_client = upload(api, headers_of(connection, "firm-b"), pdf)
    assert other_client.status_code == 202
    assert other_client.json()["id"] != first["id"]


def test_a_record_sent_to_review_names_its_flagged_fields(
    api: TestClient,
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """A quote not in the contract, given again by the repair, is flagged."""
    open_service_run(connection)
    firm_a = headers_of(connection, "firm-a")
    document = upload(api, firm_a, pdf_of_pages(["Zephyrcorp"])).json()
    empty_record["non_compete"] = {
        "evidence": [{"text": "Nothing like this is in the contract"}],
        "present": True,
    }
    provider = FakeProvider(lambda request: response(json.dumps(empty_record)))
    work_until_jobs_end(connection, database_url, s3_client, bucket, provider)

    answered = api.get(f"/v1/documents/{document['id']}", headers=firm_a).json()

    assert answered["status"] == "needs_review"
    assert answered["flagged"]
    for flag in answered["flagged"]:
        assert flag["field"] == "non_compete"
        assert flag["rule"]
        assert flag["message"]


@pytest.mark.parametrize(
    ("file", "code"),
    [
        (b"Not a PDF at all", 415),
        (b"%PDF-1.4 broken", 415),
        (b"%PDF-" + b"0" * (25 * 1024 * 1024), 413),
        # Larger than any form with an upload, so refused before it is read.
        (b"%PDF-" + b"0" * (27 * 1024 * 1024), 413),
    ],
    ids=["not a pdf", "broken pdf", "over 25 MB", "body over the limit"],
)
def test_a_file_refused_stores_nothing(
    api: TestClient,
    connection: psycopg.Connection,
    s3_client: "S3Client",
    bucket: str,
    file: bytes,
    code: int,
) -> None:
    """Refused in the request, with no row, no job and no object left behind."""
    open_service_run(connection)

    refused = upload(api, headers_of(connection, "firm-a"), file)

    assert refused.status_code == code
    assert count_rows(connection, "documents") == 0
    assert count_rows(connection, "jobs") == 0
    assert s3_client.list_objects_v2(Bucket=bucket)["KeyCount"] == 0


def test_a_pdf_over_the_page_limit_stores_nothing(
    api: TestClient,
    connection: psycopg.Connection,
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """300 pages are taken, 301 are not."""
    open_service_run(connection)
    firm_a = headers_of(connection, "firm-a")

    refused = upload(api, firm_a, pdf_of_pages(["Page"] * 301))
    taken = upload(api, firm_a, pdf_of_pages(["Page"] * 300))

    assert refused.status_code == 413
    assert "301" in refused.json()["detail"]
    assert taken.status_code == 202
    assert count_rows(connection, "documents") == 1


def test_no_upload_is_taken_while_no_service_run_is_open(
    api: TestClient,
    connection: psycopg.Connection,
    s3_client: "S3Client",
    bucket: str,
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """There is no run to queue it in, so it is refused and nothing is stored."""
    refused = upload(api, headers_of(connection, "firm-a"), pdf_of_pages(["Alpha"]))

    assert refused.status_code == 503
    assert count_rows(connection, "documents") == 0
    assert s3_client.list_objects_v2(Bucket=bucket)["KeyCount"] == 0


def test_the_61st_request_in_a_minute_is_refused(
    api: TestClient, connection: psycopg.Connection
) -> None:
    """With the default 60 a minute; another client is not held by it."""
    firm_a = headers_of(connection, "firm-a")
    answered = []
    for _ in range(61):
        answered.append(api.get("/v1/documents", headers=firm_a))

    assert [reply.status_code for reply in answered[:60]] == [200] * 60
    assert answered[60].status_code == 429
    assert 1 <= int(answered[60].headers["Retry-After"]) <= 60
    firm_b = headers_of(connection, "firm-b")
    assert api.get("/v1/documents", headers=firm_b).status_code == 200


def add_uploads_made(
    connection: psycopg.Connection, headers: Headers, count: int, hours_ago: int
) -> None:
    """Writes rows as if the client had uploaded this many files, so long ago."""
    key_id = headers["Authorization"].split("_")[1]
    connection.execute(
        "INSERT INTO audit_events (event, job_id, run_id, document_id, attempt,"
        " client_id, happened_at)"
        " SELECT 'queued', gen_random_uuid(), gen_random_uuid(), gen_random_uuid(), 0,"
        "  api_keys.client_id, now() - make_interval(hours => %s)"
        " FROM generate_series(1, %s) AS number, api_keys WHERE api_keys.id = %s",
        (hours_ago, count, key_id),
    )


def test_without_redis_requests_are_served_and_the_daily_limit_holds(
    settings: Settings,
    database_url: str,
    connection: psycopg.Connection,
    bucket: str,
    pdf_of_pages: Callable[[list[str]], bytes],
    caplog: pytest.LogCaptureFixture,
) -> None:
    """The per-minute limit waits for Redis; the 101st upload of a day is refused.

    A day is the last 24 hours, and a file uploaded before is not a new upload.
    Redis is asked once, then left alone for a while, so no request waits on it.
    """
    open_service_run(connection)
    # One request a minute: every request after the first is served only
    # because none is counted.
    firm_a = headers_of(connection, "firm-a", requests_per_minute=1)
    add_uploads_made(connection, firm_a, 100, hours_ago=25)
    unreachable = "redis://localhost:1/0"
    with (
        api_with(
            settings,
            database_url=SecretStr(database_url),
            s3_bucket=bucket,
            redis_url=unreachable,
        ) as api,
        caplog.at_level(logging.WARNING, logger="docintel.api"),
    ):
        listed = api.get("/v1/documents", headers=firm_a)
        first = upload(api, firm_a, pdf_of_pages(["Alpha"]))
        add_uploads_made(connection, firm_a, 99, hours_ago=1)
        refused = upload(api, firm_a, pdf_of_pages(["Beta"]))
        repeated = upload(api, firm_a, pdf_of_pages(["Alpha"]))

    assert listed.status_code == 200
    assert first.status_code == 202
    assert refused.status_code == 429
    # The 100th newest upload, made an hour ago, leaves the last day in 23 hours.
    assert 82_700 <= int(refused.headers["Retry-After"]) <= 82_800
    assert repeated.status_code == 200
    warnings = [record for record in caplog.records if "Redis" in record.message]
    assert len(warnings) == 1


def test_the_list_keeps_the_records_that_match_every_filter(
    api: TestClient,
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """Governing law, a clause present and an expiry before a date, page by page."""
    open_service_run(connection)
    firm_a = headers_of(connection, "firm-a")
    answers = {
        "Zephyrcorp": ("State of New York", "2026-06-30", "non_compete"),
        "Quillworks": ("Delaware", "perpetual", None),
        "Ambertide": ("New York", "2030-01-01", "exclusivity"),
    }
    records = {}
    ids = {}
    for word, (law, expires, clause) in answers.items():
        record = json.loads(json.dumps(empty_record))
        quote = [{"text": word}]
        record["governing_law"] = {"evidence": quote, "value": law}
        record["expiration_date"] = {"evidence": quote, "value": expires}
        if clause is not None:
            record[clause] = {"evidence": quote, "present": True}
        records[word] = record
        uploaded = upload(api, firm_a, pdf_of_pages([word]), file_name=f"{word}.pdf")
        ids[uploaded.json()["id"]] = word
    work_until_jobs_end(
        connection, database_url, s3_client, bucket, answers_by_word(records)
    )

    def listed(**filters: str) -> list[str]:
        page = api.get("/v1/documents", headers=firm_a, params=filters).json()
        return [ids[document["id"]] for document in page["documents"]]

    assert listed() == ["Ambertide", "Quillworks", "Zephyrcorp"]
    assert listed(governing_law="new york") == ["Ambertide", "Zephyrcorp"]
    assert listed(clause="non_compete") == ["Zephyrcorp"]
    assert listed(expiring_before="2027-01-01") == ["Zephyrcorp"]
    assert listed(governing_law="New York", expiring_before="2031-01-01") == [
        "Ambertide",
        "Zephyrcorp",
    ]
    assert listed(governing_law="delaware", clause="exclusivity") == []
    unknown = api.get("/v1/documents", headers=firm_a, params={"clause": "nope"})
    assert unknown.status_code == 422

    first_page = api.get("/v1/documents", headers=firm_a, params={"limit": 2}).json()
    after = first_page["next_after"]
    second_page = api.get(
        "/v1/documents", headers=firm_a, params={"limit": 2, "after": after}
    ).json()
    assert [ids[document["id"]] for document in first_page["documents"]] == [
        "Ambertide",
        "Quillworks",
    ]
    assert ids[after] == "Quillworks"
    assert [ids[document["id"]] for document in second_page["documents"]] == [
        "Zephyrcorp"
    ]
    assert second_page["next_after"] is None

    analytics = api.get("/v1/analytics/clauses", headers=firm_a).json()
    counts = {count["clause"]: count["contracts"] for count in analytics["clauses"]}
    assert analytics["contracts"] == 3
    assert len(counts) == 33
    assert counts["non_compete"] == 1
    assert counts["exclusivity"] == 1
    assert sum(counts.values()) == 2


def test_each_request_is_logged_as_json_without_contract_text(
    api: TestClient,
    connection: psycopg.Connection,
    pdf_of_pages: Callable[[list[str]], bytes],
    caplog: pytest.LogCaptureFixture,
) -> None:
    """One line a request, with its client, and neither the text nor the file name."""
    open_service_run(connection)
    firm_a = headers_of(connection, "firm-a")

    with caplog.at_level(logging.INFO, logger="docintel.api"):
        upload(api, firm_a, pdf_of_pages(["Zephyrcorp"]), file_name="secret.pdf")

    lines = []
    for record in caplog.records:
        if record.name == "docintel.api.app":
            lines.append(JsonFormatter().format(record))
    assert len(lines) == 1
    line = json.loads(lines[0])
    assert line["method"] == "POST"
    assert line["path"] == "/v1/documents"
    assert line["status_code"] == 202
    assert line["client_id"]
    assert "Zephyrcorp" not in lines[0]
    assert "secret" not in lines[0]


def answered_upload(
    api: TestClient,
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    headers: Headers,
    pdf: bytes,
    record: dict[str, Any],
) -> str:
    """Uploads a PDF, lets a worker answer it with the record, and returns its id."""
    document_id: str = upload(api, headers, pdf).json()["id"]
    provider = FakeProvider(lambda request: response(json.dumps(record)))
    work_until_jobs_end(connection, database_url, s3_client, bucket, provider)
    return document_id


def correct(
    api: TestClient, headers: Headers, document_id: str, field_name: str, value: Any
) -> httpx2.Response:
    """Sends a reviewer's value for one field."""
    return api.patch(
        f"/v1/documents/{document_id}/fields/{field_name}",
        headers=headers,
        json={"value": value},
    )


def test_a_correction_of_each_field_type_is_shown_and_the_answer_kept(
    api: TestClient,
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """The record shows each value and names the field; the model's stays apart."""
    open_service_run(connection)
    firm_a = headers_of(connection, "firm-a")
    document_id = answered_upload(
        api,
        connection,
        database_url,
        s3_client,
        bucket,
        firm_a,
        pdf_of_pages(["Zephyrcorp"]),
        empty_record,
    )
    values = {
        "governing_law": "Delaware",
        "parties": ["Zephyrcorp Inc."],
        "agreement_date": "2024-01-31",
        "expiration_date": "perpetual",
        "renewal_term": {"amount": 1, "unit": "years"},
        "non_compete": True,
    }

    for field_name, value in values.items():
        corrected = correct(api, firm_a, document_id, field_name, value)
        assert corrected.status_code == 200

    document = api.get(f"/v1/documents/{document_id}", headers=firm_a).json()
    assert document["record"]["governing_law"]["value"] == "Delaware"
    assert document["record"]["parties"]["names"] == ["Zephyrcorp Inc."]
    assert document["record"]["expiration_date"]["value"] == "perpetual"
    assert document["record"]["renewal_term"]["value"] == {"amount": 1, "unit": "years"}
    assert document["record"]["non_compete"]["present"] is True
    assert sorted(document["corrected"]) == sorted(values)
    assert document["status"] == "valid"
    rows = connection.execute(
        "SELECT field_name, model_value, corrected_value FROM corrections"
        " WHERE field_name IN ('non_compete', 'expiration_date') ORDER BY field_name"
    ).fetchall()
    assert rows == [
        ("expiration_date", None, "perpetual"),
        ("non_compete", False, True),
    ]
    audit = connection.execute(
        "SELECT field_name FROM audit_events WHERE event = 'corrected' ORDER BY id"
    ).fetchall()
    assert [row[0] for row in audit] == list(values)

    again = correct(api, firm_a, document_id, "governing_law", "New York")
    assert again.json()["record"]["governing_law"]["value"] == "New York"


def test_a_correction_that_cannot_be_stored_stores_nothing(
    api: TestClient,
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """Nothing is stored for any of them.

    A wrong type is 422, an unknown field or another client's document 404,
    and a document not answered yet 409.
    """
    open_service_run(connection)
    firm_a = headers_of(connection, "firm-a")
    firm_b = headers_of(connection, "firm-b")
    waiting = upload(api, firm_a, pdf_of_pages(["Quillworks"])).json()["id"]
    not_answered = correct(api, firm_a, waiting, "non_compete", True)
    document_id = answered_upload(
        api,
        connection,
        database_url,
        s3_client,
        bucket,
        firm_a,
        pdf_of_pages(["Zephyrcorp"]),
        empty_record,
    )

    wrong_type = correct(api, firm_a, document_id, "agreement_date", "31/01/2024")
    unknown_field = correct(api, firm_a, document_id, "colour", "red")
    other_client = correct(api, firm_b, document_id, "non_compete", True)
    no_value = api.patch(
        f"/v1/documents/{document_id}/fields/non_compete", headers=firm_a, json={}
    )

    assert not_answered.status_code == 409
    assert wrong_type.status_code == 422
    assert "agreement_date" in wrong_type.json()["detail"]
    assert unknown_field.status_code == 404
    assert other_client.status_code == 404
    assert no_value.status_code == 422
    assert count_rows(connection, "corrections") == 0
    corrected = connection.execute(
        "SELECT count(*) FROM audit_events WHERE event = 'corrected'"
    ).fetchone()
    assert corrected == (0,)


def test_a_record_is_reviewed_once_each_flagged_field_is_corrected_or_confirmed(
    api: TestClient,
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """Two flagged fields: after one correction it still needs review."""
    open_service_run(connection)
    firm_a = headers_of(connection, "firm-a")
    for clause in ["non_compete", "exclusivity"]:
        empty_record[clause] = {
            "evidence": [{"text": "Nothing like this is in the contract"}],
            "present": True,
        }
    document_id = answered_upload(
        api,
        connection,
        database_url,
        s3_client,
        bucket,
        firm_a,
        pdf_of_pages(["Zephyrcorp"]),
        empty_record,
    )
    flagged = api.get(f"/v1/documents/{document_id}", headers=firm_a).json()
    assert {flag["field"] for flag in flagged["flagged"]} == {
        "non_compete",
        "exclusivity",
    }

    after_one = correct(api, firm_a, document_id, "non_compete", False)
    # The model's own value confirms the field.
    after_both = correct(api, firm_a, document_id, "exclusivity", True)

    assert after_one.json()["status"] == "needs_review"
    assert after_both.json()["status"] == "reviewed"
    listed = api.get("/v1/documents", headers=firm_a).json()["documents"]
    assert listed[0]["status"] == "reviewed"
    stored = connection.execute("SELECT status FROM extractions").fetchone()
    assert stored == ("needs_review",)


def test_a_document_whose_job_runs_cannot_be_deleted(
    api: TestClient,
    connection: psycopg.Connection,
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """409 while a worker holds it; once it is done, it can be."""
    open_service_run(connection)
    firm_a = headers_of(connection, "firm-a")
    document_id = upload(api, firm_a, pdf_of_pages(["Zephyrcorp"])).json()["id"]
    job = claim_job(connection, timedelta(hours=1), CODE)
    assert job is not None

    refused = api.delete(f"/v1/documents/{document_id}", headers=firm_a)
    mark_succeeded(connection, job)
    deleted = api.delete(f"/v1/documents/{document_id}", headers=firm_a)

    assert refused.status_code == 409
    assert deleted.status_code == 204


def test_a_deletion_leaves_only_its_audit_rows(
    api: TestClient,
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """Every row and every stored file made from it goes; another client gets 404."""
    open_service_run(connection)
    firm_a = headers_of(connection, "firm-a")
    document_id = answered_upload(
        api,
        connection,
        database_url,
        s3_client,
        bucket,
        firm_a,
        pdf_of_pages(["Zephyrcorp"]),
        empty_record,
    )
    correct(api, firm_a, document_id, "non_compete", True)
    other_client = api.delete(
        f"/v1/documents/{document_id}", headers=headers_of(connection, "firm-b")
    )
    assert other_client.status_code == 404

    deleted = api.delete(f"/v1/documents/{document_id}", headers=firm_a)

    assert deleted.status_code == 204
    for table in [
        "documents",
        "jobs",
        "parsed_texts",
        "extractions",
        "field_values",
        "model_outputs",
        "validation_issues",
        "corrections",
        "cached_responses",
    ]:
        assert count_rows(connection, table) == 0, table
    assert s3_client.list_objects_v2(Bucket=bucket)["KeyCount"] == 0
    events = connection.execute(
        "SELECT event FROM audit_events WHERE document_id = %s ORDER BY id",
        (document_id,),
    ).fetchall()
    assert [row[0] for row in events] == [
        "queued",
        "started",
        "succeeded",
        "corrected",
        "deleted",
    ]
    gone = api.get(f"/v1/documents/{document_id}", headers=firm_a)
    assert gone.status_code == 404
    assert api.delete(f"/v1/documents/{document_id}", headers=firm_a).status_code == 404


def test_deleted_upload_still_counts_for_the_day(
    api: TestClient,
    connection: psycopg.Connection,
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """Deleting a PDF does not refund its upload."""
    open_service_run(connection)
    client = headers_of(connection, "firm", uploads_per_day=1)
    document = upload(api, client, pdf_of_pages(["first"])).json()["id"]
    assert api.delete(f"/v1/documents/{document}", headers=client).status_code == 204
    assert upload(api, client, pdf_of_pages(["second"])).status_code == 429


def test_last_queued_copy_releases_the_first_copys_derivatives(
    api: TestClient,
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """The last owner may have no extraction of their own."""
    open_service_run(connection)
    a, b = headers_of(connection, "a"), headers_of(connection, "b")
    pdf = pdf_of_pages(["Zephyrcorp"])
    first = answered_upload(
        api, connection, database_url, s3_client, bucket, a, pdf, empty_record
    )
    second = upload(api, b, pdf).json()["id"]
    assert api.delete(f"/v1/documents/{first}", headers=a).status_code == 204
    assert count_rows(connection, "cached_responses") == 1
    assert api.get(f"/v1/documents/{second}/pdf", headers=b).content == pdf
    assert api.delete(f"/v1/documents/{second}", headers=b).status_code == 204
    assert count_rows(connection, "shared_objects") == 0
    assert count_rows(connection, "cached_responses") == 0
    assert s3_client.list_objects_v2(Bucket=bucket)["KeyCount"] == 0


def test_a_deletion_keeps_what_another_document_of_the_same_file_uses(
    api: TestClient,
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """A CUAD document of the same PDF keeps the file, its text and the cache."""
    pdf = pdf_of_pages(["Zephyrcorp"])
    store_contract(connection, s3_client, bucket, "cuad.pdf", pdf, PARSER_NAME)
    open_service_run(connection)
    firm_a = headers_of(connection, "firm-a")
    document_id = answered_upload(
        api, connection, database_url, s3_client, bucket, firm_a, pdf, empty_record
    )
    stored_before = s3_client.list_objects_v2(Bucket=bucket)["KeyCount"]

    deleted = api.delete(f"/v1/documents/{document_id}", headers=firm_a)

    assert deleted.status_code == 204
    assert count_rows(connection, "documents") == 1
    assert count_rows(connection, "cached_responses") == 1
    assert count_rows(connection, "extractions") == 0
    assert s3_client.list_objects_v2(Bucket=bucket)["KeyCount"] == stored_before


def test_a_corrected_field_keeps_the_models_value_and_quotes(
    api: TestClient,
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """The reviewer's value is shown, beside the model's and its quote with its page."""
    open_service_run(connection)
    firm_a = headers_of(connection, "firm-a")
    empty_record["governing_law"] = {
        "evidence": [{"text": "Zephyrcorp"}],
        "value": "Delaware",
    }
    document_id = answered_upload(
        api,
        connection,
        database_url,
        s3_client,
        bucket,
        firm_a,
        pdf_of_pages(["Zephyrcorp"]),
        empty_record,
    )
    assert (
        api.get(f"/v1/documents/{document_id}", headers=firm_a).json()["model_answers"]
        == {}
    )

    correct(api, firm_a, document_id, "governing_law", "New York")
    # The model's own value: a confirmation.
    correct(api, firm_a, document_id, "non_compete", False)
    document = api.get(f"/v1/documents/{document_id}", headers=firm_a).json()

    assert document["record"]["governing_law"] == {
        "evidence": [{"text": "Zephyrcorp", "page": 1}],
        "value": "New York",
    }
    assert document["model_answers"] == {
        "governing_law": "Delaware",
        "non_compete": False,
    }
    assert document["record"]["non_compete"]["present"] is False


def test_a_client_reads_only_its_own_pdf(
    api: TestClient,
    connection: psycopg.Connection,
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """The bytes as uploaded, kept from every cache; anyone else gets 404."""
    open_service_run(connection)
    firm_a = headers_of(connection, "firm-a")
    firm_b = headers_of(connection, "firm-b")
    pdf = pdf_of_pages(["Zephyrcorp"])
    document_id = upload(api, firm_a, pdf).json()["id"]
    address = f"/v1/documents/{document_id}/pdf"

    read = api.get(address, headers=firm_a)

    assert read.status_code == 200
    assert read.content == pdf
    assert read.headers["Content-Type"] == "application/pdf"
    assert read.headers["Cache-Control"] == "private, no-store"
    assert read.headers["X-Content-Type-Options"] == "nosniff"
    assert api.get(address, headers=firm_b).status_code == 404
    assert api.get(address).status_code == 401
    unknown = f"/v1/documents/{uuid.uuid4()}/pdf"
    assert api.get(unknown, headers=firm_a).status_code == 404
    api.delete(f"/v1/documents/{document_id}", headers=firm_a)
    assert api.get(address, headers=firm_a).status_code == 404


def failed_upload(
    api: TestClient, connection: psycopg.Connection, headers: Headers, pdf: bytes
) -> str:
    """Uploads a PDF whose job then fails for good, and returns its id."""
    document_id: str = upload(api, headers, pdf).json()["id"]
    job = claim_job(connection, timedelta(hours=1), CODE)
    assert job is not None
    mark_failed(connection, job, "no text read by pdfium", try_again=False)
    return document_id


def test_the_list_finds_a_party_a_review_queue_and_failures(
    api: TestClient,
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """Party, record status and job state, with the others and page by page."""
    open_service_run(connection)
    firm_a = headers_of(connection, "firm-a")
    failed_id = failed_upload(api, connection, firm_a, pdf_of_pages(["Wrenfield"]))
    parties = {
        "Zephyrcorp": ["Zephyrcorp Inc.", "Equifax Inc."],
        "Quillworks": ["Quillworks LLC"],
        "Ambertide": ["Equifax Holdings"],
    }
    records = {}
    ids = {failed_id: "Wrenfield"}
    for word, names in parties.items():
        record = json.loads(json.dumps(empty_record))
        record["parties"] = {"evidence": [{"text": word}], "names": names}
        records[word] = record
        uploaded = upload(api, firm_a, pdf_of_pages([word]), file_name=f"{word}.pdf")
        ids[uploaded.json()["id"]] = word
    # A quote not in the contract sends Quillworks to review.
    records["Quillworks"]["non_compete"] = {
        "evidence": [{"text": "Nothing like this is in the contract"}],
        "present": True,
    }
    work_until_jobs_end(
        connection, database_url, s3_client, bucket, answers_by_word(records)
    )

    def listed(**filters: str) -> list[str]:
        page = api.get("/v1/documents", headers=firm_a, params=filters).json()
        return [ids[document["id"]] for document in page["documents"]]

    assert listed(party="EQUIFAX") == ["Ambertide", "Zephyrcorp"]
    assert listed(status="needs_review") == ["Quillworks"]
    assert listed(status="valid", party="quill") == []
    assert listed(state="failed") == ["Wrenfield"]
    assert listed(state="succeeded", party="equifax") == ["Ambertide", "Zephyrcorp"]
    rows = api.get("/v1/documents", headers=firm_a).json()["documents"]
    reasons = {ids[row["id"]]: row["failure_reason"] for row in rows}
    assert reasons["Wrenfield"] == "no text read by pdfium"
    assert reasons["Zephyrcorp"] is None
    for wrong in [{"status": "failed"}, {"state": "done"}]:
        refused = api.get("/v1/documents", headers=firm_a, params=wrong)
        assert refused.status_code == 422

    first = api.get(
        "/v1/documents", headers=firm_a, params={"party": "equifax", "limit": 1}
    ).json()
    second = api.get(
        "/v1/documents",
        headers=firm_a,
        params={"party": "equifax", "limit": 1, "after": first["next_after"]},
    ).json()
    assert [ids[row["id"]] for row in first["documents"]] == ["Ambertide"]
    assert [ids[row["id"]] for row in second["documents"]] == ["Zephyrcorp"]
    assert second["next_after"] is None


def test_a_failed_document_is_queued_again_and_answered(
    api: TestClient,
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """In the run that failed it, with its attempts reset; not an upload of the day."""
    open_service_run(connection)
    # One upload a day: the retry is not refused by it.
    firm_a = headers_of(connection, "firm-a", uploads_per_day=1)
    document_id = failed_upload(api, connection, firm_a, pdf_of_pages(["Zephyrcorp"]))

    retried = api.post(f"/v1/documents/{document_id}/retry", headers=firm_a)

    assert retried.status_code == 202
    assert retried.json()["state"] == "queued"
    assert retried.json()["record"] is None
    job = connection.execute(
        "SELECT state, attempt, failure_reason FROM jobs"
    ).fetchall()
    assert job == [("queued", 0, None)]
    assert count_rows(connection, "extractions") == 0
    events = connection.execute(
        "SELECT event, reason FROM audit_events WHERE document_id = %s ORDER BY id",
        (document_id,),
    ).fetchall()
    assert events[-2:] == [
        ("failed", "no text read by pdfium"),
        ("queued_again", "asked again by the client"),
    ]
    provider = FakeProvider(lambda request: response(json.dumps(empty_record)))
    work_until_jobs_end(connection, database_url, s3_client, bucket, provider)
    answered = api.get(f"/v1/documents/{document_id}", headers=firm_a).json()
    assert answered["state"] == "succeeded"
    assert answered["status"] == "valid"


def test_a_retry_goes_to_the_open_run_and_only_after_a_failure(
    api: TestClient,
    connection: psycopg.Connection,
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """A job failed in a closed run gets one in the open run; others are refused."""
    first_run = open_service_run(connection)
    firm_a = headers_of(connection, "firm-a")
    firm_b = headers_of(connection, "firm-b")
    failed_id = failed_upload(api, connection, firm_a, pdf_of_pages(["Zephyrcorp"]))
    queued_id = upload(api, firm_a, pdf_of_pages(["Quillworks"])).json()["id"]

    assert (
        api.post(f"/v1/documents/{queued_id}/retry", headers=firm_a).status_code == 409
    )
    other = api.post(f"/v1/documents/{failed_id}/retry", headers=firm_b)
    assert other.status_code == 404
    close_service_run(connection)
    no_run = api.post(f"/v1/documents/{failed_id}/retry", headers=firm_a)
    assert no_run.status_code == 503
    second_run = open_service_run(connection)

    retried = api.post(f"/v1/documents/{failed_id}/retry", headers=firm_a)

    assert retried.status_code == 202
    jobs = connection.execute(
        "SELECT run_id, state FROM jobs WHERE document_id = %s ORDER BY id",
        (failed_id,),
    ).fetchall()
    assert jobs == [(first_run, "failed"), (second_run, "queued")]


def test_totals_list_and_export_follow_corrections_and_deletions(
    api: TestClient,
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """The three read the current values; the model's answer, which is scored, stays."""
    open_service_run(connection)
    firm_a = headers_of(connection, "firm-a")
    firm_b = headers_of(connection, "firm-b")
    # Uploaded as contract.pdf.
    failed_upload(api, connection, firm_a, pdf_of_pages(["Wrenfield"]))
    answers = {
        "Zephyrcorp": ("State of New York", "2026-06-30", "non_compete"),
        "Quillworks": ("=HYPERLINK(1)", "perpetual", None),
        "Ambertide": ("New York", "2030-01-01", "exclusivity"),
    }
    records = {}
    ids = {}
    for word, (law, expires, clause) in answers.items():
        record = json.loads(json.dumps(empty_record))
        quote = [{"text": word}]
        record["governing_law"] = {"evidence": quote, "value": law}
        record["expiration_date"] = {"evidence": quote, "value": expires}
        if clause is not None:
            # Two quotes for one clause: the contract still counts once.
            record[clause] = {"evidence": quote + quote, "present": True}
        records[word] = record
        uploaded = upload(api, firm_a, pdf_of_pages([word]), file_name=f"{word}.pdf")
        ids[word] = uploaded.json()["id"]
    work_until_jobs_end(
        connection, database_url, s3_client, bucket, answers_by_word(records)
    )
    words = {document_id: word for word, document_id in ids.items()}

    def totals(headers: Headers = firm_a) -> dict[str, Any]:
        found: dict[str, Any] = api.get("/v1/analytics/clauses", headers=headers).json()
        found["by_clause"] = {
            count["clause"]: count["contracts"] for count in found["clauses"]
        }
        return found

    def listed(headers: Headers = firm_a, **filters: str) -> list[str]:
        page = api.get("/v1/documents", headers=headers, params=filters).json()
        return [words[document["id"]] for document in page["documents"]]

    def exported(
        headers: Headers = firm_a, **filters: str
    ) -> dict[str, dict[str, str]]:
        answer = api.get("/v1/documents.csv", headers=headers, params=filters)
        assert answer.headers["content-type"].startswith("text/csv")
        assert answer.headers["cache-control"] == "private, no-store"
        rows = list(csv.DictReader(io.StringIO(answer.text)))
        return {row["file_name"].removesuffix(".pdf"): row for row in rows}

    first = totals()
    assert first["documents"] == 4
    assert first["contracts"] == 3
    assert first["states"] == {"queued": 0, "running": 0, "succeeded": 3, "failed": 1}
    assert first["statuses"] == {"valid": 3, "needs_review": 0, "reviewed": 0}
    assert first["by_clause"]["non_compete"] == 1
    assert first["expirations"] == {
        "years": [{"year": 2026, "contracts": 1}, {"year": 2030, "contracts": 1}],
        "perpetual": 1,
        "none": 0,
    }
    assert listed(expiring_from="2027-01-01") == ["Ambertide"]
    assert listed(expiring_from="2026-01-01", expiring_before="2027-01-01") == [
        "Zephyrcorp"
    ]
    assert listed(expiration="perpetual") == ["Quillworks"]
    assert listed(expiration="none") == []
    rows = exported()
    assert sorted(rows) == ["Ambertide", "Quillworks", "Zephyrcorp", "contract"]
    assert rows["Zephyrcorp"]["non_compete"] == "yes"
    assert rows["Quillworks"]["non_compete"] == "no"
    assert rows["contract"]["state"] == "failed"
    assert rows["contract"]["non_compete"] == ""
    # A spreadsheet would run this as a formula.
    assert rows["Quillworks"]["governing_law"] == "'=HYPERLINK(1)"

    correct(api, firm_a, ids["Quillworks"], "non_compete", True)
    correct(api, firm_a, ids["Zephyrcorp"], "governing_law", "Delaware")
    correct(api, firm_a, ids["Ambertide"], "expiration_date", "2026-01-11")
    assert totals()["expirations"]["years"] == [{"year": 2026, "contracts": 2}]
    assert len(listed(expiring_from="2026-01-01", expiring_before="2027-01-01")) == 2
    correct(api, firm_a, ids["Ambertide"], "expiration_date", None)

    assert totals()["by_clause"]["non_compete"] == 2
    assert listed(clause="non_compete") == ["Quillworks", "Zephyrcorp"]
    assert listed(governing_law="new york") == ["Ambertide"]
    assert listed(expiration="none") == ["Ambertide"]
    assert totals()["expirations"]["none"] == 1
    rows = exported(clause="non_compete")
    assert sorted(rows) == ["Quillworks", "Zephyrcorp"]
    assert rows["Quillworks"]["non_compete"] == "yes"
    assert rows["Quillworks"]["corrected_fields"] == "non_compete"
    # The scorer reads the model's answer, which a correction leaves as it was.
    model_answer = connection.execute(
        "SELECT present FROM field_values JOIN extractions"
        " ON extractions.id = field_values.extraction_id"
        " WHERE extractions.document_id = %s AND field_name = 'non_compete'",
        (ids["Quillworks"],),
    ).fetchone()
    assert model_answer == (False,)

    assert api.delete(f"/v1/documents/{ids['Zephyrcorp']}", headers=firm_a).status_code
    assert totals()["by_clause"]["non_compete"] == 1
    assert totals()["documents"] == 3
    assert listed(clause="non_compete") == ["Quillworks"]
    assert sorted(exported()) == ["Ambertide", "Quillworks", "contract"]

    other = totals(firm_b)
    assert other["documents"] == 0
    assert sum(other["by_clause"].values()) == 0
    assert listed(firm_b) == []
    assert exported(firm_b) == {}


def test_export_uses_one_snapshot_during_a_correction(
    api: TestClient,
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A concurrent correction takes effect on the next export."""
    from docintel.api import routes

    open_service_run(connection)
    client = headers_of(connection, "firm")
    doc = answered_upload(
        api,
        connection,
        database_url,
        s3_client,
        bucket,
        client,
        pdf_of_pages(["Zephyrcorp"]),
        empty_record,
    )
    correct(api, client, doc, "non_compete", True)
    read = routes.read_current_values

    def correct_after_filtering(*args: Any) -> Any:
        correct(api, client, doc, "non_compete", False)
        return read(*args)

    with monkeypatch.context() as patch:
        patch.setattr(routes, "read_current_values", correct_after_filtering)
        response = api.get("/v1/documents.csv?clause=non_compete", headers=client)
    assert [
        row["non_compete"] for row in csv.DictReader(io.StringIO(response.text))
    ] == ["yes"]
    after = api.get("/v1/documents.csv?clause=non_compete", headers=client)
    assert list(csv.DictReader(io.StringIO(after.text))) == []


def test_a_record_names_its_source_and_its_corrections(
    api: TestClient,
    connection: psycopg.Connection,
    database_url: str,
    s3_client: "S3Client",
    bucket: str,
    empty_record: dict[str, Any],
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """The file, run, parser, model and prompt, and each correction in order."""
    open_service_run(connection)
    firm_a = headers_of(connection, "firm-a")
    pdf = pdf_of_pages(["Zephyrcorp"])
    document_id = answered_upload(
        api, connection, database_url, s3_client, bucket, firm_a, pdf, empty_record
    )
    correct(api, firm_a, document_id, "governing_law", "Delaware")
    correct(api, firm_a, document_id, "governing_law", "New York")

    document = api.get(f"/v1/documents/{document_id}", headers=firm_a).json()
    source = document["source"]
    assert source["pdf_sha256"] == hashlib.sha256(pdf).hexdigest()
    assert source["parser"] == PARSER_NAME
    assert source["parser_version"] is not None
    assert source["model"] is not None
    assert source["prompt_version"] == "1"
    history = document["corrections"]
    assert [entry["corrected_value"] for entry in history] == ["Delaware", "New York"]
    assert [entry["model_value"] for entry in history] == [None, None]


def test_a_folder_is_imported_once_however_often_it_is_sent(
    api: TestClient,
    connection: psycopg.Connection,
    pdf_of_pages: Callable[[list[str]], bytes],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Files are counted apart from documents; sending again queues nothing twice."""
    open_service_run(connection)
    api.headers.update(headers_of(connection, "firm-a"))
    # Names in lower case, so they are sent in the same order on every system.
    for word in ["ambertide", "quillworks", "zephyrcorp"]:
        (tmp_path / f"{word}.pdf").write_bytes(pdf_of_pages([word]))
    (tmp_path / "copies").mkdir()
    (tmp_path / "copies" / "zephyrcorp again.pdf").write_bytes(
        pdf_of_pages(["zephyrcorp"])
    )
    (tmp_path / "notes.pdf").write_text("Not a PDF, whatever its name says.")

    # The network goes down after the first two files: ambertide and the copy.
    post = api.post
    sent = []

    def post_until_cut(*args: Any, **kwargs: Any) -> httpx2.Response:
        sent.append(args)
        if len(sent) > 2:
            raise httpx2.ConnectError("the network went down")
        return post(*args, **kwargs)

    monkeypatch.setattr(api, "post", post_until_cut)
    cut = count_submissions(list(import_folder(api, tmp_path)))
    assert cut.outcomes == {"new": 2, "reused": 0, "rejected": 0, "unresolved": 3}
    monkeypatch.setattr(api, "post", post)

    again = list(import_folder(api, tmp_path))
    outcomes = {submission.path.name: submission.outcome for submission in again}
    assert outcomes == {
        "ambertide.pdf": "reused",
        "zephyrcorp again.pdf": "reused",
        "notes.pdf": "rejected",
        "quillworks.pdf": "new",
        "zephyrcorp.pdf": "reused",
    }
    totals = count_submissions(again)
    assert totals.files == 5
    assert totals.documents == 3
    assert count_rows(connection, "documents") == 3
    assert count_rows(connection, "jobs") == 3

    first = count_submissions(list(import_folder(api, tmp_path)))
    assert first.outcomes == {"new": 0, "reused": 4, "rejected": 1, "unresolved": 0}
    assert count_rows(connection, "jobs") == 3

    original = next(s for s in again if s.path.name == "quillworks.pdf")
    (tmp_path / "quillworks.pdf").write_bytes(pdf_of_pages(["quillworks, amended"]))
    changed = count_submissions(list(import_folder(api, tmp_path)))
    assert changed.jobs_queued == 1
    assert count_rows(connection, "documents") == 4
    assert count_rows(connection, "jobs") == 4
    kept = api.get(f"/v1/documents/{original.document_id}")
    assert kept.status_code == 200
    assert kept.json()["file_name"] == "quillworks.pdf"
