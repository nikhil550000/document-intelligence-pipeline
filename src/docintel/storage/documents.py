"""Rows for the stored documents and for the text each parser read from them."""

from uuid import UUID

import psycopg
from psycopg.rows import TupleRow


def has_parsed_text(
    connection: psycopg.Connection[TupleRow],
    sha256: str,
    parser: str,
    parser_version: str,
) -> bool:
    """Says whether this version of the parser has read CUAD's PDF with this hash."""
    row = connection.execute(
        "SELECT 1 FROM parsed_texts"
        " JOIN documents ON documents.id = parsed_texts.document_id"
        " WHERE documents.sha256 = %s AND documents.client_id IS NULL"
        " AND parsed_texts.parser = %s AND parsed_texts.parser_version = %s",
        (sha256, parser, parser_version),
    ).fetchone()
    return row is not None


def add_document(
    connection: psycopg.Connection[TupleRow],
    sha256: str,
    file_name: str,
    byte_size: int,
    made_from: UUID | None = None,
) -> UUID:
    """Writes a row for CUAD's PDF unless it has one, and returns the row's id.

    `made_from` is the document a scanned-looking copy was drawn from.
    """
    connection.execute(
        "INSERT INTO documents (sha256, file_name, byte_size, made_from)"
        " VALUES (%s, %s, %s, %s) ON CONFLICT (sha256, client_id) DO NOTHING",
        (sha256, file_name, byte_size, made_from),
    )
    row = connection.execute(
        "SELECT id FROM documents WHERE sha256 = %s AND client_id IS NULL", (sha256,)
    ).fetchone()
    # Written just above, or there already.
    assert row is not None
    document_id: UUID = row[0]
    return document_id


def add_parsed_text(
    connection: psycopg.Connection[TupleRow],
    document_id: UUID,
    parser: str,
    parser_version: str,
    text_sha256: str,
    parse_seconds: float,
) -> None:
    """Writes the row that ties a document to the text a parser read from it."""
    connection.execute(
        "INSERT INTO parsed_texts"
        " (document_id, parser, parser_version, text_sha256, parse_seconds)"
        " VALUES (%s, %s, %s, %s, %s)",
        (document_id, parser, parser_version, text_sha256, parse_seconds),
    )


def read_document(
    connection: psycopg.Connection[TupleRow], document_id: UUID
) -> tuple[str, UUID | None]:
    """Returns the hash of a document's PDF, and the document it was drawn from."""
    row = connection.execute(
        "SELECT sha256, made_from FROM documents WHERE id = %s", (document_id,)
    ).fetchone()
    # A job's document cannot be removed while the job exists.
    assert row is not None
    return row[0], row[1]
