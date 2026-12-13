"""A reviewer's corrections of a record's fields, and the review they complete."""

from typing import Any
from uuid import UUID

import psycopg
from psycopg.rows import TupleRow
from psycopg.types.json import Jsonb

from docintel.domain.record import answer_key
from docintel.storage.uploads import WITH_NEWEST_JOB, read_flags


class NoRecordError(Exception):
    """The document has no record to correct: its job has not answered it."""


def add_correction(
    connection: psycopg.Connection[TupleRow],
    client_id: UUID,
    document_id: UUID,
    field_name: str,
    value: Any,
) -> bool:
    """Stores a correction of one field of the client's record, with its audit row.

    The value must already be checked as the field's type. Once every field
    flagged in a record sent to review has a correction, the review is done.

    Returns:
        False when the client has no such document.

    Raises:
        NoRecordError: The document has no record yet.
    """
    with connection.transaction():
        # The document's row is locked, so it cannot be deleted meanwhile.
        row = connection.execute(
            "SELECT extractions.id, extractions.record, extractions.parts,"
            " extractions.status, extractions.reviewed_at"
            f" FROM documents{WITH_NEWEST_JOB}"
            " WHERE documents.id = %s AND documents.client_id = %s"
            " FOR UPDATE OF documents",
            (document_id, client_id),
        ).fetchone()
        if row is None:
            return False
        extraction_id, record, parts, status, reviewed_at = row
        if record is None:
            raise NoRecordError("the document has no record yet")
        model_value = record[field_name][answer_key(field_name)]
        connection.execute(
            "INSERT INTO corrections (extraction_id, field_name, model_value,"
            " corrected_value, client_id) VALUES (%s, %s, %s, %s, %s)",
            (extraction_id, field_name, Jsonb(model_value), Jsonb(value), client_id),
        )
        connection.execute(
            "INSERT INTO audit_events (event, document_id, client_id, field_name)"
            " VALUES ('corrected', %s, %s, %s)",
            (document_id, client_id, field_name),
        )
        if status == "needs_review" and reviewed_at is None:
            mark_reviewed_if_done(connection, extraction_id, parts)
    return True


def mark_reviewed_if_done(
    connection: psycopg.Connection[TupleRow], extraction_id: int, parts: int
) -> None:
    """Marks a record reviewed when each of its flagged fields has a correction.

    A problem that names no field, such as an answer that was not JSON, has
    no field to correct, so it does not hold the review back.
    """
    flagged = set()
    for flag in read_flags(connection, extraction_id, parts):
        if flag.field is not None:
            flagged.add(flag.field)
    rows = connection.execute(
        "SELECT DISTINCT field_name FROM corrections WHERE extraction_id = %s",
        (extraction_id,),
    ).fetchall()
    corrected = {row[0] for row in rows}
    if flagged <= corrected:
        connection.execute(
            "UPDATE extractions SET reviewed_at = now() WHERE id = %s",
            (extraction_id,),
        )
