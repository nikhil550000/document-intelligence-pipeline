"""A client's uploads: storing one with its job, and reading back states and records.

A document's record is the answer to its newest job: a document gets a second
job only when its client asks for it again with `force`.
"""

import hashlib
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING, Any
from uuid import UUID

import psycopg
from psycopg.rows import TupleRow

from docintel.domain.fields import CLAUSE_FIELD_NAMES
from docintel.domain.record import answer_key
from docintel.storage.jobs import Job, add_jobs, queue_failed_again
from docintel.storage.objects import get_object, put_object

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client

# Each document with its newest job, and that job's answer once there is one.
WITH_NEWEST_JOB = (
    " JOIN LATERAL (SELECT run_id, state, failure_reason FROM jobs"
    "  WHERE jobs.document_id = documents.id ORDER BY jobs.id DESC LIMIT 1)"
    "  AS newest_job ON true"
    " LEFT JOIN extractions ON extractions.run_id = newest_job.run_id"
    "  AND extractions.document_id = documents.id"
)
# The record's status as a client sees it: reviewed once its review is done, and
# valid when a repair made it pass, as nothing in it is in doubt.
SHOWN_STATUS = (
    "CASE WHEN extractions.reviewed_at IS NOT NULL THEN 'reviewed'"
    " WHEN extractions.status = 'repaired' THEN 'valid'"
    " ELSE extractions.status END"
)


class NoServiceRunError(Exception):
    """No service run is open, so an upload has nowhere to be queued."""


class NotFailedError(Exception):
    """The document's newest job did not fail, so there is nothing to send again."""


class DayLimitError(Exception):
    """The client has made as many uploads as it may in a day."""

    def __init__(self, wait: timedelta) -> None:
        """Keeps how long until the client may upload again."""
        super().__init__(f"the daily upload limit is reached; wait {wait}")
        self.wait = wait


@dataclass(frozen=True)
class Flag:
    """A problem that sent a record to review, and the field it is on."""

    field: str | None
    rule: str
    message: str


@dataclass(frozen=True)
class Source:
    """Where a record came from: the file, and what read and answered it."""

    pdf_sha256: str
    run_id: UUID
    parser: str
    # None when the parsed text is no longer stored.
    parser_version: str | None
    model: str
    prompt_version: str
    code_sha256: str | None
    git_commit: str


@dataclass(frozen=True)
class CorrectionMade:
    """One correction of a field, oldest first: the model's value and the reviewer's."""

    field: str
    model_value: Any
    corrected_value: Any
    made_at: datetime


@dataclass(frozen=True)
class Upload:
    """A client's document as the client sees it: its job, then its record."""

    id: UUID
    file_name: str
    uploaded_at: datetime
    state: str
    failure_reason: str | None
    status: str | None
    # With each corrected field's newest correction in place of the model's answer.
    record: dict[str, Any] | None
    flagged: list[Flag]
    corrected: list[str]
    # The model's own value of each corrected field, by field name.
    model_answers: dict[str, Any]
    source: Source | None
    corrections: list[CorrectionMade]


@dataclass(frozen=True)
class UploadSummary:
    """One line of a client's list of documents."""

    id: UUID
    file_name: str
    uploaded_at: datetime
    state: str
    status: str | None
    failure_reason: str | None


@dataclass(frozen=True)
class ClauseCount:
    """How many of a client's contracts contain a clause."""

    clause: str
    contracts: int


def add_upload(
    connection: psycopg.Connection[TupleRow],
    s3_client: "S3Client",
    bucket: str,
    client_id: UUID,
    pdf: bytes,
    file_name: str,
    parser: str,
    text_page_share: float,
    force: bool,
) -> tuple[UUID, bool]:
    """Stores a client's PDF with its row and queues its job, in one transaction.

    The same bytes again from the same client queue nothing, unless `force`,
    and then only when the open service run has no job for them yet: that run
    would give the answer it already gave, from its cache.

    Returns:
        The document's id, and whether a job was queued for it.

    Raises:
        NoServiceRunError: No service run is open.
        DayLimitError: A new document would go over the client's daily limit.
    """
    sha256 = hashlib.sha256(pdf).hexdigest()
    with connection.transaction():
        # Shared, so the run cannot be closed before this job is in it.
        run = connection.execute(
            "SELECT id FROM runs WHERE service AND closed_at IS NULL FOR SHARE"
        ).fetchone()
        if run is None:
            raise NoServiceRunError("no service run is open")
        run_id: UUID = run[0]
        # Locked, so two uploads at once cannot both take the last one of the day.
        limit = connection.execute(
            "SELECT uploads_per_day FROM clients WHERE id = %s FOR UPDATE",
            (client_id,),
        ).fetchone()
        # The client was found by its key in this request.
        assert limit is not None
        lock_file(connection, sha256)
        stored = connection.execute(
            "SELECT id FROM documents WHERE sha256 = %s AND client_id = %s",
            (sha256, client_id),
        ).fetchone()
        if stored is not None:
            document_id: UUID = stored[0]
            if not force or has_job(connection, run_id, document_id):
                return document_id, False
            add_jobs(connection, run_id, [document_id], parser)
            return document_id, True
        wait = wait_for_day_limit(connection, client_id, limit[0])
        if wait is not None:
            raise DayLimitError(wait)
        # Before the row, so a worker never takes a job whose PDF is not there.
        put_object(s3_client, bucket, pdf)
        row = connection.execute(
            "INSERT INTO documents (sha256, file_name, byte_size, client_id,"
            " text_page_share) VALUES (%s, %s, %s, %s, %s) RETURNING id",
            (sha256, file_name, len(pdf), client_id, text_page_share),
        ).fetchone()
        # INSERT ... RETURNING gives one row.
        assert row is not None
        document_id = row[0]
        add_jobs(connection, run_id, [document_id], parser)
    return document_id, True


def retry_upload(
    connection: psycopg.Connection[TupleRow], client_id: UUID, document_id: UUID
) -> bool:
    """Queues a client's failed document again, in the open service run.

    Its failed job is queued again when the open run holds it; else the open run
    gets a new job for it, as `force` gives. It is not an upload, so it does not
    count in the day's.

    Returns:
        False when the client has no such document.

    Raises:
        NoServiceRunError: No service run is open.
        NotFailedError: The document's newest job did not fail.
    """
    with connection.transaction():
        run = connection.execute(
            "SELECT id FROM runs WHERE service AND closed_at IS NULL FOR SHARE"
        ).fetchone()
        if run is None:
            raise NoServiceRunError("no service run is open")
        # Locked, so a deletion or a second retry of the document waits for this one.
        row = connection.execute(
            "SELECT jobs.id, jobs.run_id, jobs.state, jobs.attempt, jobs.parser"
            " FROM documents JOIN jobs ON jobs.document_id = documents.id"
            " WHERE documents.id = %s AND documents.client_id = %s"
            " ORDER BY jobs.id DESC LIMIT 1 FOR UPDATE",
            (document_id, client_id),
        ).fetchone()
        if row is None:
            return False
        job_id, job_run_id, state, attempt, parser = row
        if state != "failed":
            raise NotFailedError(f"the document's job is {state}")
        if job_run_id == run[0]:
            job = Job(job_id, job_run_id, document_id, attempt, parser)
            queue_failed_again(connection, job, "asked again by the client")
        else:
            add_jobs(connection, run[0], [document_id], parser)
    return True


def lock_file(connection: psycopg.Connection[TupleRow], sha256: str) -> None:
    """Holds the file's lock until the transaction ends.

    Uploads and deletions of the same file take it, so a deletion never removes
    a stored file that an upload is about to point a new document at.
    """
    connection.execute(
        "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (sha256,)
    )


def has_job(
    connection: psycopg.Connection[TupleRow], run_id: UUID, document_id: UUID
) -> bool:
    """Says whether the run has a job for the document."""
    row = connection.execute(
        "SELECT 1 FROM jobs WHERE run_id = %s AND document_id = %s",
        (run_id, document_id),
    ).fetchone()
    return row is not None


def wait_for_day_limit(
    connection: psycopg.Connection[TupleRow], client_id: UUID, uploads_per_day: int
) -> timedelta | None:
    """Returns how long until the client may upload again, or None if it may now.

    A day is the last 24 hours, so the limit frees one upload at a time, as
    each upload turns a day old, instead of all at midnight.
    """
    # The first queue event survives deletion. Later runs of the same document
    # do not count as new uploads, even after the first event ages out.
    row = connection.execute(
        "SELECT min(happened_at) + interval '24 hours' - now() FROM audit_events"
        " WHERE client_id = %s AND event = 'queued' GROUP BY document_id"
        " HAVING min(happened_at) > now() - interval '24 hours'"
        " ORDER BY min(happened_at) DESC OFFSET %s LIMIT 1",
        (client_id, uploads_per_day - 1),
    ).fetchone()
    if row is None:
        return None
    wait: timedelta = row[0]
    return wait


def read_upload(
    connection: psycopg.Connection[TupleRow], client_id: UUID, document_id: UUID
) -> Upload | None:
    """Returns the client's document, or None when the client has no such document."""
    row = connection.execute(
        "SELECT documents.file_name, documents.created_at, newest_job.state,"
        f" newest_job.failure_reason, extractions.id, {SHOWN_STATUS},"
        " extractions.record, extractions.parts"
        f" FROM documents{WITH_NEWEST_JOB}"
        " WHERE documents.id = %s AND documents.client_id = %s",
        (document_id, client_id),
    ).fetchone()
    if row is None:
        return None
    file_name, uploaded_at, state, failure_reason = row[0], row[1], row[2], row[3]
    extraction_id, status, record, parts = row[4], row[5], row[6], row[7]
    flagged = []
    corrected = []
    model_answers = {}
    source = None
    history = []
    if record is not None:
        flagged = read_flags(connection, extraction_id, parts)
        for field_name, value in read_corrections(connection, extraction_id):
            key = answer_key(field_name)
            model_answers[field_name] = record[field_name][key]
            record[field_name][key] = value
            corrected.append(field_name)
        source = read_source(connection, extraction_id)
        history = read_history(connection, extraction_id)
    return Upload(
        id=document_id,
        file_name=file_name,
        uploaded_at=uploaded_at,
        state=state,
        failure_reason=failure_reason,
        status=status,
        record=record,
        flagged=flagged,
        corrected=corrected,
        model_answers=model_answers,
        source=source,
        corrections=history,
    )


def read_pdf(
    connection: psycopg.Connection[TupleRow],
    s3_client: "S3Client",
    bucket: str,
    client_id: UUID,
    document_id: UUID,
) -> bytes | None:
    """Returns the client's PDF, or None when the client has no such document."""
    # The share lock waits for a deletion under way, so its file is never read
    # half removed; it is held until the file is read.
    row = connection.execute(
        "SELECT sha256 FROM documents WHERE id = %s AND client_id = %s FOR SHARE",
        (document_id, client_id),
    ).fetchone()
    if row is None:
        return None
    return get_object(s3_client, bucket, row[0])


def read_corrections(
    connection: psycopg.Connection[TupleRow], extraction_id: int
) -> list[tuple[str, Any]]:
    """Returns each corrected field of a record with its newest value, by field name."""
    # DISTINCT ON keeps the first row of each field in the order given: its newest.
    rows = connection.execute(
        "SELECT DISTINCT ON (field_name) field_name, corrected_value FROM corrections"
        " WHERE extraction_id = %s ORDER BY field_name, id DESC",
        (extraction_id,),
    ).fetchall()
    return [(row[0], row[1]) for row in rows]


def read_history(
    connection: psycopg.Connection[TupleRow], extraction_id: int
) -> list[CorrectionMade]:
    """Returns every correction of a record, oldest first."""
    rows = connection.execute(
        "SELECT field_name, model_value, corrected_value, created_at FROM corrections"
        " WHERE extraction_id = %s ORDER BY id",
        (extraction_id,),
    ).fetchall()
    history = []
    for row in rows:
        history.append(
            CorrectionMade(
                field=row[0], model_value=row[1], corrected_value=row[2], made_at=row[3]
            )
        )
    return history


def read_source(connection: psycopg.Connection[TupleRow], extraction_id: int) -> Source:
    """Returns the file, run, parser, model and prompt a record was answered with."""
    # An upload's job names the parser chosen for it; a run's own contracts are
    # read by the parser of the run's configuration.
    row = connection.execute(
        "SELECT documents.sha256, runs.id, used.parser,"
        " (SELECT parser_version FROM parsed_texts"
        "  WHERE parsed_texts.document_id = documents.id"
        "  AND parsed_texts.parser = used.parser ORDER BY created_at DESC LIMIT 1),"
        " runs.config -> 'model' ->> 'name', runs.config ->> 'prompt_version',"
        " runs.code_sha256, runs.git_commit"
        " FROM extractions JOIN runs ON runs.id = extractions.run_id"
        " JOIN documents ON documents.id = extractions.document_id"
        " JOIN jobs ON jobs.run_id = runs.id AND jobs.document_id = documents.id,"
        " LATERAL (SELECT coalesce(jobs.parser, runs.config ->> 'parser') AS parser)"
        "  AS used"
        " WHERE extractions.id = %s",
        (extraction_id,),
    ).fetchone()
    # A record is answered by a job of its run.
    assert row is not None
    return Source(
        pdf_sha256=row[0],
        run_id=row[1],
        parser=row[2],
        parser_version=row[3],
        model=row[4],
        prompt_version=row[5],
        code_sha256=row[6],
        git_commit=row[7],
    )


def read_flags(
    connection: psycopg.Connection[TupleRow], extraction_id: int, parts: int
) -> list[Flag]:
    """Returns the errors that decided a record's status, in the order found.

    Those of the merged record for a contract answered in parts; else those of
    the answer kept last, which is the repair's when there was one.
    """
    if parts > 1:
        rows = connection.execute(
            "SELECT field_name, rule, message FROM merged_record_issues"
            " WHERE extraction_id = %s AND severity = 'error' ORDER BY position",
            (extraction_id,),
        ).fetchall()
    else:
        rows = connection.execute(
            "SELECT field_name, rule, message FROM validation_issues"
            " WHERE extraction_id = %s AND severity = 'error' AND output_kind ="
            "  CASE WHEN EXISTS (SELECT 1 FROM model_outputs"
            "   WHERE extraction_id = %s AND kind = 'repair')"
            "  THEN 'repair' ELSE 'first' END"
            " ORDER BY position",
            (extraction_id, extraction_id),
        ).fetchall()
    return [Flag(field=row[0], rule=row[1], message=row[2]) for row in rows]


@dataclass(frozen=True)
class Filters:
    """What a client's documents are filtered by; None keeps every document.

    Each reads the current values: the newest correction, else the model's answer.
    """

    # Kept when the governing law contains this, in any case.
    governing_law: str | None = None
    # Kept when this clause is present.
    clause: str | None = None
    # Kept when the initial term ends on a date in [from, before).
    expiring_from: date | None = None
    expiring_before: date | None = None
    # "perpetual" or "none": kept when the initial term has no end date for that reason.
    expiration: str | None = None
    # Kept when a party's name contains this, in any case.
    party: str | None = None
    # The record's status as the client sees it.
    status: str | None = None
    # The state of the document's newest job.
    state: str | None = None


def current_value_is(condition: str) -> str:
    """A condition on one current value of the row's record, for a WHERE clause."""
    return (
        "EXISTS (SELECT 1 FROM current_values"
        f" WHERE current_values.extraction_id = extractions.id AND {condition})"
    )


def filter_conditions(filters: Filters) -> tuple[list[str], list[Any]]:
    """The SQL conditions and their parameters for the filters given."""
    conditions = []
    parameters: list[Any] = []
    if filters.governing_law is not None:
        conditions.append(
            current_value_is(
                "field_name = 'governing_law'"
                " AND strpos(lower(text_value), lower(%s)) > 0"
            )
        )
        parameters.append(filters.governing_law)
    if filters.clause is not None:
        conditions.append(current_value_is("field_name = %s AND value = 'true'"))
        parameters.append(filters.clause)
    if filters.expiring_from is not None:
        conditions.append(
            current_value_is("field_name = 'expiration_date' AND date_value >= %s")
        )
        parameters.append(filters.expiring_from)
    if filters.expiring_before is not None:
        conditions.append(
            current_value_is("field_name = 'expiration_date' AND date_value < %s")
        )
        parameters.append(filters.expiring_before)
    if filters.expiration == "perpetual":
        conditions.append(
            current_value_is(
                "field_name = 'expiration_date' AND text_value = 'perpetual'"
            )
        )
    if filters.expiration == "none":
        conditions.append(
            current_value_is("field_name = 'expiration_date' AND value = 'null'")
        )
    if filters.party is not None:
        # A list of names; anything else, such as a value never given, has none.
        conditions.append(
            current_value_is(
                "field_name = 'parties' AND EXISTS (SELECT 1 FROM"
                " jsonb_array_elements_text(CASE WHEN jsonb_typeof(value) = 'array'"
                "  THEN value ELSE '[]' END) AS name"
                " WHERE strpos(lower(name), lower(%s)) > 0)"
            )
        )
        parameters.append(filters.party)
    if filters.status is not None:
        conditions.append(f"{SHOWN_STATUS} = %s")
        parameters.append(filters.status)
    if filters.state is not None:
        conditions.append("newest_job.state = %s")
        parameters.append(filters.state)
    return conditions, parameters


def list_uploads(
    connection: psycopg.Connection[TupleRow],
    client_id: UUID,
    filters: Filters,
    limit: int | None,
    after: UUID | None = None,
) -> list[UploadSummary]:
    """Returns the client's documents, newest first, matching every filter.

    Args:
        connection: The database.
        client_id: Whose documents.
        filters: What to keep.
        limit: The most documents to return; None for all.
        after: The last document of the page before, to start after it.
    """
    conditions, parameters = filter_conditions(filters)
    conditions.insert(0, "documents.client_id = %s")
    parameters.insert(0, client_id)
    if after is not None:
        # Ids are made in time order, so this is where the page before ended.
        conditions.append("documents.id < %s")
        parameters.append(after)
    query = (
        "SELECT documents.id, documents.file_name, documents.created_at,"
        f" newest_job.state, {SHOWN_STATUS}, newest_job.failure_reason"
        f" FROM documents{WITH_NEWEST_JOB}"
        f" WHERE {' AND '.join(conditions)} ORDER BY documents.id DESC"
    )
    if limit is not None:
        query += " LIMIT %s"
        parameters.append(limit)
    rows = connection.execute(query, parameters).fetchall()
    summaries = []
    for row in rows:
        summaries.append(
            UploadSummary(
                id=row[0],
                file_name=row[1],
                uploaded_at=row[2],
                state=row[3],
                status=row[4],
                failure_reason=row[5],
            )
        )
    return summaries


def read_current_values(
    connection: psycopg.Connection[TupleRow], client_id: UUID, document_ids: list[UUID]
) -> dict[UUID, dict[str, tuple[Any, bool]]]:
    """Each answered document's current values, as (value, corrected) by field name."""
    rows = connection.execute(
        "SELECT document_id, field_name, value, corrected FROM current_values"
        " WHERE client_id = %s AND document_id = ANY(%s)",
        (client_id, document_ids),
    ).fetchall()
    values: dict[UUID, dict[str, tuple[Any, bool]]] = {}
    for document_id, field_name, value, corrected in rows:
        values.setdefault(document_id, {})[field_name] = (value, corrected)
    return values


@dataclass(frozen=True)
class Totals:
    """A client's portfolio in numbers, each read from the current values."""

    # Documents with a record, the denominator of every clause count.
    contracts: int
    clauses: list[ClauseCount]
    documents: int
    # Documents by their newest job's state: queued, running, succeeded, failed.
    states: dict[str, int]
    # Records by status as the client sees it: valid, needs_review, reviewed.
    statuses: dict[str, int]
    # Initial terms ending in each year, by year, oldest first.
    expirations_by_year: dict[int, int]
    perpetual: int
    # Records with no end of the initial term stated.
    no_expiration: int


def read_totals(connection: psycopg.Connection[TupleRow], client_id: UUID) -> Totals:
    """Counts a client's documents by state, status, clause and end of the initial term.

    A document waiting or failed has no record, so it is in no clause's count,
    never counted as a contract without the clause.
    """
    states = connection.execute(
        f"SELECT newest_job.state, count(*) FROM documents{WITH_NEWEST_JOB}"
        " WHERE documents.client_id = %s GROUP BY newest_job.state",
        (client_id,),
    ).fetchall()
    statuses = connection.execute(
        f"SELECT {SHOWN_STATUS}, count(*) FROM documents{WITH_NEWEST_JOB}"
        " WHERE documents.client_id = %s AND extractions.record IS NOT NULL"
        " GROUP BY 1",
        (client_id,),
    ).fetchall()
    present = connection.execute(
        "SELECT field_name, count(*) FROM current_values"
        " WHERE client_id = %s AND value = 'true' GROUP BY field_name",
        (client_id,),
    ).fetchall()
    ends = connection.execute(
        "SELECT extract(year FROM date_value)::integer,"
        " text_value = 'perpetual', count(*)"
        " FROM current_values WHERE client_id = %s AND field_name = 'expiration_date'"
        " GROUP BY 1, 2",
        (client_id,),
    ).fetchall()
    by_state = dict.fromkeys(["queued", "running", "succeeded", "failed"], 0)
    by_state.update(dict(states))
    by_status = dict.fromkeys(["valid", "needs_review", "reviewed"], 0)
    by_status.update(dict(statuses))
    found: dict[str, int] = dict(present)
    clauses = []
    for clause in CLAUSE_FIELD_NAMES:
        clauses.append(ClauseCount(clause=clause, contracts=found.get(clause, 0)))
    by_year: dict[int, int] = {}
    perpetual = 0
    no_expiration = 0
    for year, is_perpetual, count in sorted(ends, key=lambda row: row[0] or 0):
        if year is not None:
            by_year[year] = count
        elif is_perpetual:
            perpetual = count
        else:
            no_expiration += count
    return Totals(
        contracts=sum(by_status.values()),
        clauses=clauses,
        documents=sum(by_state.values()),
        states=by_state,
        statuses=by_status,
        expirations_by_year=by_year,
        perpetual=perpetual,
        no_expiration=no_expiration,
    )
