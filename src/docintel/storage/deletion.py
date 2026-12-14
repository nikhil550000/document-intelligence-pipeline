"""Deleting a client's document, and everything made from it."""

from typing import TYPE_CHECKING
from uuid import UUID

import psycopg
from psycopg.rows import TupleRow

from docintel.storage.jobs import complete_run_if_ended
from docintel.storage.uploads import lock_file

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client

# Each place a row can name a stored object by its hash.
OBJECT_USED = (
    "SELECT 1 FROM documents WHERE sha256 = %(key)s"
    " UNION ALL SELECT 1 FROM parsed_texts WHERE text_sha256 = %(key)s"
    " UNION ALL SELECT 1 FROM model_outputs WHERE response_sha256 = %(key)s"
    " UNION ALL SELECT 1 FROM extractions WHERE response_sha256 = %(key)s"
    " UNION ALL SELECT 1 FROM cached_responses WHERE response_sha256 = %(key)s"
    " UNION ALL SELECT 1 FROM shared_objects WHERE object_sha256 = %(key)s"
    " LIMIT 1"
)


class JobRunningError(Exception):
    """A worker is answering the document now, so it cannot be deleted yet."""


def delete_upload(
    connection: psycopg.Connection[TupleRow],
    s3_client: "S3Client",
    bucket: str,
    client_id: UUID,
    document_id: UUID,
) -> bool:
    """Deletes a client's document: its rows, its PDF, texts and cached answers.

    A stored object is kept while another row still names it, and all of them,
    with the cached answers, while another document has the same file: that
    document is answered from them. Its audit rows stay, and a new one says it
    was deleted.

    Returns:
        False when the client has no such document.

    Raises:
        JobRunningError: One of the document's jobs is running.
    """
    with connection.transaction():
        row = connection.execute(
            "SELECT sha256 FROM documents WHERE id = %s AND client_id = %s FOR UPDATE",
            (document_id, client_id),
        ).fetchone()
        if row is None:
            return False
        sha256: str = row[0]
        lock_file(connection, sha256)
        # Locked, so no worker takes one of them while they are deleted.
        jobs = connection.execute(
            "SELECT run_id, state FROM jobs WHERE document_id = %s FOR UPDATE",
            (document_id,),
        ).fetchall()
        for _, state in jobs:
            if state == "running":
                raise JobRunningError("a worker is answering the document")
        objects = connection.execute(
            "SELECT text_sha256, NULL FROM parsed_texts WHERE document_id = %s"
            " UNION SELECT model_outputs.response_sha256, model_outputs.request_sha256"
            " FROM model_outputs"
            " JOIN extractions ON extractions.id = model_outputs.extraction_id"
            " WHERE extractions.document_id = %s",
            (document_id, document_id),
        ).fetchall()

        # Field values, problems, outputs and corrections go with the extractions.
        connection.execute(
            "DELETE FROM extractions WHERE document_id = %s", (document_id,)
        )
        connection.execute("DELETE FROM jobs WHERE document_id = %s", (document_id,))
        connection.execute(
            "DELETE FROM parsed_texts WHERE document_id = %s", (document_id,)
        )
        connection.execute("DELETE FROM documents WHERE id = %s", (document_id,))
        connection.execute(
            "INSERT INTO audit_events (event, document_id, client_id)"
            " VALUES ('deleted', %s, %s)",
            (document_id, client_id),
        )
        # A closed run whose last waiting job was this document's is now done.
        for run_id in {job[0] for job in jobs}:
            complete_run_if_ended(connection, run_id)

        shared = connection.execute(
            "SELECT 1 FROM documents WHERE sha256 = %s", (sha256,)
        ).fetchone()
        if shared is not None:
            with connection.cursor() as cursor:
                cursor.executemany(
                    "INSERT INTO shared_objects VALUES (%s, %s, %s)"
                    " ON CONFLICT DO NOTHING",
                    [(sha256, key, request) for key, request in objects],
                )
            return True
        objects += connection.execute(
            "DELETE FROM shared_objects WHERE pdf_sha256 = %s"
            " RETURNING object_sha256, request_sha256",
            (sha256,),
        ).fetchall()
        requests = [request for _, request in objects if request is not None]
        cached = connection.execute(
            "DELETE FROM cached_responses WHERE request_sha256 = ANY(%s)"
            " AND NOT EXISTS (SELECT 1 FROM model_outputs"
            "  WHERE model_outputs.request_sha256 = cached_responses.request_sha256)"
            " AND NOT EXISTS (SELECT 1 FROM shared_objects"
            "  WHERE shared_objects.request_sha256 = cached_responses.request_sha256)"
            " RETURNING response_sha256",
            (requests,),
        ).fetchall()
        keys = {sha256}
        keys.update(key for key, _ in objects)
        keys.update(row[0] for row in cached)
        # Before the rows are committed: if the store fails, the rows stay and
        # the deletion can be asked for again, rather than files left unnamed.
        for key in sorted(keys):
            if connection.execute(OBJECT_USED, {"key": key}).fetchone() is None:
                s3_client.delete_object(Bucket=bucket, Key=key)
    return True
