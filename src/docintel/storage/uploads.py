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
# The record's status as a client sees it: reviewed once its review is done.
SHOWN_STATUS = (
    "CASE WHEN extractions.reviewed_at IS NOT NULL THEN 'reviewed'"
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
    # The upload that has to leave the last 24 hours before another fits.
    row = connection.execute(
        "SELECT created_at + interval '1 day' - now() FROM documents"
        " WHERE client_id = %s AND created_at > now() - interval '1 day'"
        " ORDER BY created_at DESC OFFSET %s LIMIT 1",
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
    if record is not None:
        flagged = read_flags(connection, extraction_id, parts)
        for field_name, value in read_corrections(connection, extraction_id):
            key = answer_key(field_name)
            model_answers[field_name] = record[field_name][key]
            record[field_name][key] = value
            corrected.append(field_name)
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


def list_uploads(
    connection: psycopg.Connection[TupleRow],
    client_id: UUID,
    limit: int,
    after: UUID | None = None,
    governing_law: str | None = None,
    clause: str | None = None,
    expiring_before: date | None = None,
    party: str | None = None,
    status: str | None = None,
    state: str | None = None,
) -> list[UploadSummary]:
    """Returns a page of the client's documents, newest first, matching every filter.

    Args:
        connection: The database.
        client_id: Whose documents.
        limit: The most documents to return.
        after: The last document of the page before, to start after it.
        governing_law: Kept when the governing law contains this, in any case.
        clause: Kept when the record finds this clause present.
        expiring_before: Kept when the contract expires before this date.
        party: Kept when a party's name contains this, in any case.
        status: Kept when the record's status, as the client sees it, is this.
        state: Kept when the document's newest job is in this state.
    """
    conditions = ["documents.client_id = %s"]
    parameters: list[Any] = [client_id]
    if after is not None:
        # Ids are made in time order, so this is where the page before ended.
        conditions.append("documents.id < %s")
        parameters.append(after)
    if governing_law is not None:
        conditions.append(
            "EXISTS (SELECT 1 FROM field_values WHERE extraction_id = extractions.id"
            " AND field_name = 'governing_law'"
            " AND strpos(lower(text_value), lower(%s)) > 0)"
        )
        parameters.append(governing_law)
    if clause is not None:
        conditions.append(
            "EXISTS (SELECT 1 FROM field_values WHERE extraction_id = extractions.id"
            " AND field_name = %s AND present)"
        )
        parameters.append(clause)
    if expiring_before is not None:
        conditions.append(
            "EXISTS (SELECT 1 FROM field_values WHERE extraction_id = extractions.id"
            " AND field_name = 'expiration_date' AND date_value < %s)"
        )
        parameters.append(expiring_before)
    if party is not None:
        conditions.append(
            "EXISTS (SELECT 1 FROM field_values, unnest(party_names) AS name"
            " WHERE extraction_id = extractions.id AND field_name = 'parties'"
            " AND strpos(lower(name), lower(%s)) > 0)"
        )
        parameters.append(party)
    if status is not None:
        conditions.append(f"{SHOWN_STATUS} = %s")
        parameters.append(status)
    if state is not None:
        conditions.append("newest_job.state = %s")
        parameters.append(state)
    parameters.append(limit)
    rows = connection.execute(
        "SELECT documents.id, documents.file_name, documents.created_at,"
        f" newest_job.state, {SHOWN_STATUS}, newest_job.failure_reason"
        f" FROM documents{WITH_NEWEST_JOB}"
        f" WHERE {' AND '.join(conditions)} ORDER BY documents.id DESC LIMIT %s",
        parameters,
    ).fetchall()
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


def count_clauses(
    connection: psycopg.Connection[TupleRow], client_id: UUID
) -> tuple[int, list[ClauseCount]]:
    """Counts the client's answered contracts, and those that contain each clause.

    Returns:
        How many contracts have a record, and for every clause type, in the
        record's order, how many of them contain it.
    """
    answered = connection.execute(
        f"SELECT count(*) FROM documents{WITH_NEWEST_JOB}"
        " WHERE documents.client_id = %s AND extractions.record IS NOT NULL",
        (client_id,),
    ).fetchone()
    # count(*) gives one row.
    assert answered is not None
    rows = connection.execute(
        "SELECT field_values.field_name, count(*)"
        f" FROM documents{WITH_NEWEST_JOB}"
        " JOIN field_values ON field_values.extraction_id = extractions.id"
        " WHERE documents.client_id = %s AND field_values.present"
        " GROUP BY field_values.field_name",
        (client_id,),
    ).fetchall()
    found: dict[str, int] = dict(rows)
    counts = []
    for clause in CLAUSE_FIELD_NAMES:
        counts.append(ClauseCount(clause=clause, contracts=found.get(clause, 0)))
    return answered[0], counts
