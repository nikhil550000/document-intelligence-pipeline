"""Tests for clients, their keys, and the documents each client owns."""

from collections.abc import Callable
from pathlib import Path

import psycopg
import pytest
from test_migrations_on_postgres import apply_files_up_to
from typer.testing import CliRunner

from docintel import cli
from docintel.storage.clients import (
    add_client,
    create_key,
    find_client,
    revoke_key,
)
from docintel.storage.documents import add_document
from docintel.storage.migrations import MIGRATIONS_FOLDER, apply_migrations

runner = CliRunner()


def test_a_key_finds_its_client_until_it_is_revoked(
    connection: psycopg.Connection,
) -> None:
    """Revoking one key leaves the client's other key working."""
    client_id = add_client(connection, "firm-a", 60, 100)
    key = create_key(connection, client_id)
    other_key = create_key(connection, client_id)

    assert find_client(connection, key) == client_id

    key_id = key.split("_")[1]
    assert revoke_key(connection, key_id) is True
    assert find_client(connection, key) is None
    assert find_client(connection, other_key) == client_id
    # Revoked already, so there is nothing left to revoke.
    assert revoke_key(connection, key_id) is False


@pytest.mark.parametrize(
    "change",
    [
        lambda key: key[:-1] + ("A" if key[-1] != "A" else "B"),
        lambda key: key.replace("dip_", "xyz_"),
        lambda key: key.rsplit("_", 1)[0],
        lambda key: "",
    ],
    ids=["wrong secret", "wrong prefix", "no secret", "empty"],
)
def test_a_changed_key_finds_no_client(
    connection: psycopg.Connection, change: Callable[[str], str]
) -> None:
    """Only the exact key works, even with the right id in it."""
    key = create_key(connection, add_client(connection, "firm-a", 60, 100))

    assert find_client(connection, change(key)) is None


def test_the_secret_is_stored_only_as_its_hash(connection: psycopg.Connection) -> None:
    """Nothing in the database holds the secret itself."""
    key = create_key(connection, add_client(connection, "firm-a", 60, 100))
    secret = key.split("_", 2)[2]

    row = connection.execute("SELECT api_keys::text FROM api_keys").fetchone()
    assert row is not None
    assert secret not in row[0]


def test_the_commands_write_an_audit_row_each_and_never_show_a_secret_again(
    database_url: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Add a client, make a key, list it, revoke it, as a person at the console."""
    apply_migrations(database_url, MIGRATIONS_FOLDER)
    monkeypatch.setenv("DOCINTEL_DATABASE_URL", database_url)

    added = runner.invoke(cli.app, ["client", "add", "firm-a"])
    created = runner.invoke(cli.app, ["key", "create", "firm-a"])
    key = created.output.splitlines()[0]
    key_id = key.split("_")[1]
    listed = runner.invoke(cli.app, ["key", "list", "firm-a"])
    revoked = runner.invoke(cli.app, ["key", "revoke", key_id])
    listed_after = runner.invoke(cli.app, ["key", "list", "firm-a"])

    assert added.exit_code == 0
    assert "60 requests a minute, 100 uploads a day" in added.output
    assert created.exit_code == 0
    assert key.startswith("dip_")
    assert listed.exit_code == 0
    assert key_id in listed.output and "in use" in listed.output
    assert key.split("_", 2)[2] not in listed.output
    assert revoked.exit_code == 0
    assert "revoked" in listed_after.output
    with psycopg.connect(database_url) as connection:
        rows = connection.execute(
            "SELECT event, key_id FROM audit_events ORDER BY id"
        ).fetchall()
    assert rows == [
        ("client_added", None),
        ("key_created", key_id),
        ("key_revoked", key_id),
    ]


def test_the_commands_refuse_what_does_not_exist_or_exists_already(
    database_url: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each refusal says why and exits with an error."""
    apply_migrations(database_url, MIGRATIONS_FOLDER)
    monkeypatch.setenv("DOCINTEL_DATABASE_URL", database_url)
    runner.invoke(cli.app, ["client", "add", "firm-a"])

    twice = runner.invoke(cli.app, ["client", "add", "firm-a"])
    no_client = runner.invoke(cli.app, ["key", "create", "firm-b"])
    no_key = runner.invoke(cli.app, ["key", "revoke", "0123abcd"])

    assert twice.exit_code == 1 and "exists already" in twice.output
    assert no_client.exit_code == 1 and "No client is named firm-b" in no_client.output
    assert no_key.exit_code == 1 and "No key in use" in no_key.output


def test_audit_rows_of_keys_cannot_be_changed_or_removed(
    connection: psycopg.Connection,
) -> None:
    """The rule that guards the job rows guards these too."""
    create_key(connection, add_client(connection, "firm-a", 60, 100))

    for statement in [
        "UPDATE audit_events SET key_id = 'changed'",
        "DELETE FROM audit_events",
    ]:
        with pytest.raises(psycopg.errors.RaiseException):
            connection.execute(statement)


def test_each_client_owns_its_own_row_of_the_same_file(
    connection: psycopg.Connection,
) -> None:
    """Two firms upload the same NDA; CUAD has it too; each row is apart."""
    cuad_id = add_document(connection, "a" * 64, "nda.pdf", 9)
    firm_ids = []
    for name in ["firm-a", "firm-b"]:
        client_id = add_client(connection, name, 60, 100)
        row = connection.execute(
            "INSERT INTO documents (sha256, file_name, byte_size, client_id)"
            " VALUES (%s, 'nda.pdf', 9, %s) RETURNING id",
            ("a" * 64, client_id),
        ).fetchone()
        assert row is not None
        firm_ids.append(row[0])

    assert len({cuad_id, *firm_ids}) == 3
    # CUAD's row is found again, not written twice.
    assert add_document(connection, "a" * 64, "nda.pdf", 9) == cuad_id
    with pytest.raises(psycopg.errors.UniqueViolation):
        connection.execute(
            "INSERT INTO documents (sha256, file_name, byte_size, client_id)"
            " SELECT sha256, file_name, byte_size, client_id FROM documents"
            " WHERE id = %s",
            (firm_ids[0],),
        )


def test_documents_stored_before_clients_existed_belong_to_none(
    database_url: str, tmp_path: Path
) -> None:
    """CUAD's documents keep their ids and are found as before."""
    apply_files_up_to(database_url, 14, tmp_path)
    with psycopg.connect(database_url, autocommit=True) as connection:
        row = connection.execute(
            "INSERT INTO documents (sha256, file_name, byte_size)"
            " VALUES (%s, 'a.pdf', 9) RETURNING id",
            ("b" * 64,),
        ).fetchone()
        assert row is not None
        stored_id = row[0]

        apply_migrations(database_url, MIGRATIONS_FOLDER)

        row = connection.execute(
            "SELECT client_id FROM documents WHERE id = %s", (stored_id,)
        ).fetchone()
        assert row == (None,)
        assert add_document(connection, "b" * 64, "a.pdf", 9) == stored_id
