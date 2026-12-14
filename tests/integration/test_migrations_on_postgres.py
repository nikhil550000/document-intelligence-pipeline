"""Tests for applying the SQL files to a real Postgres."""

import shutil
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from pathlib import Path

import psycopg
import pytest
from psycopg.types.json import Jsonb

from docintel.storage.migrations import (
    MIGRATIONS_FOLDER,
    MigrationError,
    apply_migrations,
    list_migration_files,
)
from docintel.storage.runs import find_cached_response

FIRST_TABLES = {
    "documents",
    "runs",
    "extractions",
    "field_values",
    "gold_values",
    "scores",
}


def table_names(database_url: str) -> set[str]:
    """Returns the names of the tables in the database."""
    with psycopg.connect(database_url) as connection:
        rows = connection.execute(
            "SELECT table_name FROM information_schema.tables"
            " WHERE table_schema = 'public'"
        ).fetchall()
    names = set()
    for (name,) in rows:
        names.add(name)
    return names


def applied_file_names(database_url: str) -> list[str]:
    """Returns the files the database records as applied, in order."""
    with psycopg.connect(database_url) as connection:
        rows = connection.execute(
            "SELECT file_name FROM schema_migrations ORDER BY file_name"
        ).fetchall()
    names = []
    for (name,) in rows:
        names.append(name)
    return names


def test_the_first_run_applies_every_file_and_a_second_run_applies_none(
    database_url: str,
) -> None:
    """The project's own files make the first tables, and only once."""
    first_run = apply_migrations(database_url, MIGRATIONS_FOLDER)
    second_run = apply_migrations(database_url, MIGRATIONS_FOLDER)

    assert first_run == [
        "0001_first_tables.sql",
        "0002_parsed_texts.sql",
        "0003_runs_and_failures.sql",
        "0004_jobs.sql",
        "0005_failed_jobs.sql",
        "0006_runs_code.sql",
        "0007_runs_trace_text.sql",
        "0008_problem_severity.sql",
        "0009_cached_responses.sql",
        "0010_model_outputs.sql",
        "0011_scores_of_first_answers.sql",
        "0012_runs_parser_version.sql",
        "0013_documents_made_from.sql",
        "0014_parts.sql",
        "0015_clients.sql",
        "0016_service.sql",
        "0017_corrections.sql",
        "0018_current_values.sql",
        "0019_shared_objects.sql",
    ]
    assert second_run == []
    assert table_names(database_url) >= FIRST_TABLES


def apply_files_up_to(database_url: str, last_number: int, folder: Path) -> None:
    """Brings the database to how it was before the files after a number existed."""
    for path in list_migration_files(MIGRATIONS_FOLDER):
        if int(path.name[:4]) <= last_number:
            shutil.copy(path, folder)
    apply_migrations(database_url, folder)


def add_old_extraction(
    connection: psycopg.Connection,
    request_sha256: str,
    response_sha256: str,
    status: str = "valid",
) -> int:
    """Writes a run of one contract as it was stored before the answers had a table."""
    row = connection.execute(
        "WITH run AS ("
        " INSERT INTO runs (config_name, config, git_commit, contract_list,"
        " cost_ceiling_usd) VALUES ('a-config', '{}', %s, 'smoke', 1) RETURNING id),"
        " document AS ("
        " INSERT INTO documents (sha256, file_name, byte_size) VALUES (%s, 'a.pdf', 9)"
        " ON CONFLICT (sha256) DO UPDATE SET byte_size = 9 RETURNING id)"
        " INSERT INTO extractions (run_id, document_id, status, record, model,"
        " prompt_version, schema_version, request_sha256, response_sha256, from_cache,"
        " input_tokens, cached_input_tokens, output_tokens, cost_usd, extract_seconds,"
        " total_seconds) SELECT run.id, document.id, %s, '{}', 'a-model', '1',"
        " '1', %s, %s, false, 100, 20, 50, 0.01, 2, 2.5 FROM run, document"
        " RETURNING id",
        ("a" * 40, "b" * 64, status, request_sha256, response_sha256),
    ).fetchone()
    assert row is not None
    extraction_id: int = row[0]
    return extraction_id


def test_answers_stored_before_their_table_existed_are_found_in_it(
    database_url: str, tmp_path: Path
) -> None:
    """Each request once, with the answer it got first, so nothing is paid for again."""
    apply_files_up_to(database_url, 8, tmp_path)
    with psycopg.connect(database_url, autocommit=True) as connection:
        add_old_extraction(connection, "1" * 64, "c" * 64)
        add_old_extraction(connection, "1" * 64, "d" * 64)
        add_old_extraction(connection, "2" * 64, "e" * 64)

        apply_migrations(database_url, MIGRATIONS_FOLDER)

        assert find_cached_response(connection, "1" * 64) == "c" * 64
        assert find_cached_response(connection, "2" * 64) == "e" * 64
        assert find_cached_response(connection, "3" * 64) is None


def test_a_contract_stored_before_repairs_existed_has_its_answer_as_first_output(
    database_url: str, tmp_path: Path
) -> None:
    """Nothing in an older run is lost, and its problems belong to that output."""
    apply_files_up_to(database_url, 9, tmp_path)
    with psycopg.connect(database_url, autocommit=True) as connection:
        valid = add_old_extraction(connection, "1" * 64, "c" * 64)
        flagged = add_old_extraction(connection, "2" * 64, "d" * 64, "needs_review")
        connection.execute(
            "INSERT INTO validation_issues (extraction_id, position, layer, rule,"
            " message, severity) VALUES (%s, 0, 'grounding', 'a_rule', 'a', 'error')",
            (flagged,),
        )

        apply_migrations(database_url, MIGRATIONS_FOLDER)

        outputs = connection.execute(
            "SELECT extraction_id, kind, request_sha256, response_sha256, from_cache,"
            " input_tokens, cached_input_tokens, output_tokens, cost_usd, seconds,"
            " record, passed FROM model_outputs ORDER BY extraction_id"
        ).fetchall()
        taken = (False, 100, 20, 50, Decimal("0.01"), 2, {})
        assert outputs == [
            (valid, "first", "1" * 64, "c" * 64, *taken, True),
            (flagged, "first", "2" * 64, "d" * 64, *taken, False),
        ]
        problems = connection.execute(
            "SELECT extraction_id, output_kind, rule FROM validation_issues"
        ).fetchall()
        assert problems == [(flagged, "first", "a_rule")]


def test_a_contract_stored_before_parts_existed_was_sent_whole(
    database_url: str, tmp_path: Path
) -> None:
    """Its answers and their problems are of part 1; a failed contract has no parts."""
    apply_files_up_to(database_url, 11, tmp_path)
    with psycopg.connect(database_url, autocommit=True) as connection:
        flagged = add_old_extraction(connection, "1" * 64, "c" * 64, "needs_review")
        connection.execute(
            "INSERT INTO model_outputs (extraction_id, kind, request_sha256,"
            " response_sha256, from_cache, input_tokens, cached_input_tokens,"
            " output_tokens, cost_usd, seconds, passed)"
            " VALUES (%s, 'first', %s, %s, false, 100, 20, 50, 0.01, 2, false)",
            (flagged, "1" * 64, "c" * 64),
        )
        connection.execute(
            "INSERT INTO validation_issues (extraction_id, output_kind, position,"
            " layer, rule, message, severity)"
            " VALUES (%s, 'first', 0, 'grounding', 'a_rule', 'a', 'error')",
            (flagged,),
        )
        failed = add_old_extraction(connection, "2" * 64, "d" * 64)
        connection.execute(
            "UPDATE extractions SET status = 'failed', record = NULL,"
            " response_sha256 = NULL, failure_reason = 'timed out' WHERE id = %s",
            (failed,),
        )

        apply_migrations(database_url, MIGRATIONS_FOLDER)

        parts = connection.execute(
            "SELECT id, parts FROM extractions ORDER BY id"
        ).fetchall()
        assert parts == [(flagged, 1), (failed, None)]
        output = connection.execute("SELECT part, kind FROM model_outputs").fetchall()
        assert output == [(1, "first")]
        problems = connection.execute(
            "SELECT part, output_kind, rule FROM validation_issues"
        ).fetchall()
        assert problems == [(1, "first", "a_rule")]


def test_a_run_queued_before_parsers_had_versions_on_runs_gets_its_parsers(
    database_url: str, tmp_path: Path
) -> None:
    """The only version of its parser stored; a run with no such text gets none."""
    apply_files_up_to(database_url, 11, tmp_path)
    with psycopg.connect(database_url, autocommit=True) as connection:
        extraction_id = add_old_extraction(connection, "1" * 64, "c" * 64)
        connection.execute(
            "UPDATE runs SET config = %s"
            " WHERE id = (SELECT run_id FROM extractions WHERE id = %s)",
            (Jsonb({"parser": "pdfium"}), extraction_id),
        )
        connection.execute(
            "INSERT INTO parsed_texts (document_id, parser, parser_version,"
            " text_sha256, parse_seconds) SELECT id, 'pdfium', 'pdfium 1', %s, 1"
            " FROM documents",
            ("e" * 64,),
        )
        add_old_extraction(connection, "2" * 64, "d" * 64)

        apply_migrations(database_url, MIGRATIONS_FOLDER)

        versions = connection.execute(
            "SELECT parser_version FROM runs ORDER BY started_at, id"
        ).fetchall()
        assert versions == [("pdfium 1",), ("not recorded",)]


def test_only_the_new_file_is_applied(database_url: str, tmp_path: Path) -> None:
    """A database that is one file behind gets that one file."""
    (tmp_path / "0001_a.sql").write_text("CREATE TABLE a (x int);", encoding="utf-8")
    apply_migrations(database_url, tmp_path)
    (tmp_path / "0002_b.sql").write_text("CREATE TABLE b (x int);", encoding="utf-8")

    applied = apply_migrations(database_url, tmp_path)

    assert applied == ["0002_b.sql"]
    assert applied_file_names(database_url) == ["0001_a.sql", "0002_b.sql"]


def test_a_failing_file_leaves_nothing_behind(
    database_url: str, tmp_path: Path
) -> None:
    """A file that breaks halfway is undone whole, and is not recorded as applied."""
    (tmp_path / "0001_a.sql").write_text("CREATE TABLE a (x int);", encoding="utf-8")
    (tmp_path / "0002_b.sql").write_text(
        "CREATE TABLE b (x int); SELECT * FROM no_such_table;", encoding="utf-8"
    )

    with pytest.raises(psycopg.errors.UndefinedTable):
        apply_migrations(database_url, tmp_path)

    assert "a" in table_names(database_url)
    assert "b" not in table_names(database_url)
    assert applied_file_names(database_url) == ["0001_a.sql"]


def test_a_file_changed_after_it_was_applied_is_refused(
    database_url: str, tmp_path: Path
) -> None:
    """An edit to an applied file never reaches the database, so it is an error."""
    file = tmp_path / "0001_a.sql"
    file.write_text("CREATE TABLE a (x int);", encoding="utf-8")
    apply_migrations(database_url, tmp_path)
    file.write_text("CREATE TABLE a (x bigint);", encoding="utf-8")

    with pytest.raises(MigrationError, match="changed after it was applied"):
        apply_migrations(database_url, tmp_path)


def test_an_applied_file_that_is_gone_is_refused(
    database_url: str, tmp_path: Path
) -> None:
    """The database has a change that the code no longer knows about."""
    file = tmp_path / "0001_a.sql"
    file.write_text("CREATE TABLE a (x int);", encoding="utf-8")
    apply_migrations(database_url, tmp_path)
    file.unlink()

    with pytest.raises(MigrationError, match="its file is gone"):
        apply_migrations(database_url, tmp_path)


def test_a_new_file_numbered_before_an_applied_one_is_refused(
    database_url: str, tmp_path: Path
) -> None:
    """It would run after 0003 here but before 0003 on a new database."""
    (tmp_path / "0001_a.sql").write_text("CREATE TABLE a (x int);", encoding="utf-8")
    (tmp_path / "0003_c.sql").write_text("CREATE TABLE c (x int);", encoding="utf-8")
    apply_migrations(database_url, tmp_path)
    (tmp_path / "0002_b.sql").write_text("CREATE TABLE b (x int);", encoding="utf-8")

    with pytest.raises(MigrationError, match="numbered before 0003_c.sql"):
        apply_migrations(database_url, tmp_path)


def test_two_processes_migrating_at_once_apply_each_file_once(
    database_url: str, tmp_path: Path
) -> None:
    """Started together, the second waits for the first and then finds nothing to do."""
    # The sleep keeps the first one inside its transaction while the second starts.
    (tmp_path / "0001_a.sql").write_text(
        "CREATE TABLE a (x int); SELECT pg_sleep(1);", encoding="utf-8"
    )

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(apply_migrations, database_url, tmp_path)
        second = pool.submit(apply_migrations, database_url, tmp_path)
        results = [first.result(), second.result()]

    assert sorted(results) == [[], ["0001_a.sql"]]
    assert applied_file_names(database_url) == ["0001_a.sql"]
