"""Tests for the API against the local Postgres, object store and Redis."""

import json
import logging
import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import TYPE_CHECKING, Any

import httpx2
import psycopg
import pytest
import redis
from fastapi.testclient import TestClient
from pydantic import SecretStr
from worker_runs import FakeProvider, open_service_run, response, work_until_jobs_end

from docintel.api.app import make_app
from docintel.config import Settings
from docintel.storage.clients import add_client, create_key, revoke_key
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
        "INSERT INTO documents (sha256, file_name, byte_size, client_id, created_at)"
        " SELECT encode(sha256(convert_to(%s || number, 'UTF8')), 'hex'),"
        "  'earlier.pdf', 1, api_keys.client_id, now() - make_interval(hours => %s)"
        " FROM generate_series(1, %s) AS number, api_keys WHERE api_keys.id = %s",
        (f"{hours_ago}:", hours_ago, count, key_id),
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
