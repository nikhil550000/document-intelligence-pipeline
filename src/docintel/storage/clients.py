"""Clients, the keys they call the API with, and the audit rows of both."""

import hashlib
import hmac
import secrets
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

import psycopg
from psycopg.rows import TupleRow

# Marks a string as a key of this service, so a leaked one is easy to recognise.
KEY_PREFIX = "dip"


@dataclass(frozen=True)
class KeyInfo:
    """What may be shown about a key: never its secret."""

    id: str
    created_at: datetime
    revoked_at: datetime | None


def hash_of_secret(secret: str) -> str:
    """Returns the SHA-256 of a key's secret, as stored.

    A fast hash is enough: the secret is 256 random bits, so it cannot be guessed,
    unlike a password a person chose.
    """
    return hashlib.sha256(secret.encode()).hexdigest()


def add_audit_event(
    connection: psycopg.Connection[TupleRow],
    event: str,
    client_id: UUID,
    key_id: str | None = None,
) -> None:
    """Writes the audit row of a change to a client or its keys."""
    connection.execute(
        "INSERT INTO audit_events (event, client_id, key_id) VALUES (%s, %s, %s)",
        (event, client_id, key_id),
    )


def add_client(
    connection: psycopg.Connection[TupleRow],
    name: str,
    requests_per_minute: int,
    uploads_per_day: int,
) -> UUID:
    """Writes a client with its limits, and returns its id."""
    with connection.transaction():
        row = connection.execute(
            "INSERT INTO clients (name, requests_per_minute, uploads_per_day)"
            " VALUES (%s, %s, %s) RETURNING id",
            (name, requests_per_minute, uploads_per_day),
        ).fetchone()
        assert row is not None
        client_id: UUID = row[0]
        add_audit_event(connection, "client_added", client_id)
    return client_id


def read_client_id(connection: psycopg.Connection[TupleRow], name: str) -> UUID | None:
    """Returns the id of the client with this name, or None when there is none."""
    row = connection.execute(
        "SELECT id FROM clients WHERE name = %s", (name,)
    ).fetchone()
    if row is None:
        return None
    client_id: UUID = row[0]
    return client_id


def read_requests_per_minute(
    connection: psycopg.Connection[TupleRow], client_id: UUID
) -> int:
    """Returns how many requests a minute the client may make."""
    row = connection.execute(
        "SELECT requests_per_minute FROM clients WHERE id = %s", (client_id,)
    ).fetchone()
    # Called for a client just found by its key; a client is never removed.
    assert row is not None
    limit: int = row[0]
    return limit


def create_key(connection: psycopg.Connection[TupleRow], client_id: UUID) -> str:
    """Makes a key for a client and returns it. It cannot be read back later."""
    key_id = secrets.token_hex(4)
    secret = secrets.token_urlsafe(32)
    with connection.transaction():
        connection.execute(
            "INSERT INTO api_keys (id, client_id, secret_sha256) VALUES (%s, %s, %s)",
            (key_id, client_id, hash_of_secret(secret)),
        )
        add_audit_event(connection, "key_created", client_id, key_id)
    return f"{KEY_PREFIX}_{key_id}_{secret}"


def revoke_key(connection: psycopg.Connection[TupleRow], key_id: str) -> bool:
    """Revokes a key, and says whether there was a key in use with this id."""
    with connection.transaction():
        row = connection.execute(
            "UPDATE api_keys SET revoked_at = now()"
            " WHERE id = %s AND revoked_at IS NULL RETURNING client_id",
            (key_id,),
        ).fetchone()
        if row is None:
            return False
        add_audit_event(connection, "key_revoked", row[0], key_id)
    return True


def list_keys(
    connection: psycopg.Connection[TupleRow], client_id: UUID
) -> list[KeyInfo]:
    """Returns a client's keys, oldest first."""
    rows = connection.execute(
        "SELECT id, created_at, revoked_at FROM api_keys"
        " WHERE client_id = %s ORDER BY created_at, id",
        (client_id,),
    ).fetchall()
    keys = []
    for key_id, created_at, revoked_at in rows:
        keys.append(KeyInfo(id=key_id, created_at=created_at, revoked_at=revoked_at))
    return keys


def find_client(connection: psycopg.Connection[TupleRow], key: str) -> UUID | None:
    """Returns the client a key belongs to, or None for a wrong or revoked key."""
    parts = key.split("_", 2)
    if len(parts) != 3 or parts[0] != KEY_PREFIX:
        return None
    key_id = parts[1]
    secret = parts[2]
    row = connection.execute(
        "SELECT client_id, secret_sha256 FROM api_keys"
        " WHERE id = %s AND revoked_at IS NULL",
        (key_id,),
    ).fetchone()
    if row is None:
        return None
    # In constant time, so how long the check takes tells nothing about the hash.
    if not hmac.compare_digest(hash_of_secret(secret), row[1]):
        return None
    client_id: UUID = row[0]
    return client_id
