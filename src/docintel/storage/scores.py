"""Rows for CUAD's answers and for the scores of a run, and what a report reads."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

import psycopg
from psycopg.rows import TupleRow
from psycopg.types.json import Jsonb

# A scanned-looking copy is named as the document it was drawn from, whose CUAD
# answers it has, in every file of a run's results alike.
CONTRACT_NAME = "coalesce(originals.file_name, documents.file_name)"
WITH_ORIGINALS = (
    " LEFT JOIN documents AS originals ON originals.id = documents.made_from"
)


@dataclass(frozen=True)
class RunRow:
    """What a run was and how it ended."""

    run_id: UUID
    config_name: str
    config: dict[str, Any]
    git_commit: str
    contract_list: str
    cost_ceiling_usd: Decimal
    status: str
    stop_reason: str | None
    started_at: datetime
    finished_at: datetime | None
    # Whether its traces carry the contracts' text and the model's answers.
    trace_contract_text: bool
    parser_version: str
    # A service run not yet closed, which never ends by itself.
    open_service: bool


@dataclass(frozen=True)
class ExtractionRow:
    """One contract of a run, as the report needs it."""

    extraction_id: int
    document_id: UUID
    file_name: str
    status: str
    record: dict[str, Any] | None
    # The record of the model's first answer for each part, in order: None for one
    # that did not load, and none at all when the contract's calls all failed.
    first_records: list[dict[str, Any] | None]
    # How many parts the contract was answered in; None when it failed.
    parts: int | None
    # Why there is no record: the failure, or the first problem of the last answer.
    reason: str | None
    model: str
    prompt_version: str
    schema_version: str
    from_cache: bool
    input_tokens: int
    cached_input_tokens: int
    output_tokens: int
    cost_usd: Decimal
    # The parser's time, when the text was stored; 0 when nothing was read.
    parse_seconds: float
    extract_seconds: float | None
    total_seconds: float


def replace_gold_values(
    connection: psycopg.Connection[TupleRow],
    rows: list[tuple[UUID, str, str, str | None, list[Any] | None]],
) -> None:
    """Writes CUAD's answer for each field of some documents, replacing older ones.

    Args:
        connection: The database.
        rows: Document, field, kind, skip rule and accepted values.
    """
    document_ids = []
    for row in rows:
        if row[0] not in document_ids:
            document_ids.append(row[0])
    with connection.transaction(), connection.cursor() as cursor:
        cursor.execute(
            "DELETE FROM gold_values WHERE document_id = ANY(%s)", (document_ids,)
        )
        # One COPY for all rows: on this machine every statement costs a round trip.
        with cursor.copy(
            "COPY gold_values"
            " (document_id, field_name, kind, skip_rule, accepted_values) FROM STDIN"
        ) as copy:
            for document_id, field_name, kind, skip_rule, accepted_values in rows:
                values = None
                if accepted_values is not None:
                    values = Jsonb(accepted_values)
                copy.write_row((document_id, field_name, kind, skip_rule, values))


def read_gold_values(
    connection: psycopg.Connection[TupleRow], document_ids: list[UUID]
) -> dict[UUID, list[tuple[str, str, str | None, list[Any] | None]]]:
    """Reads CUAD's answer for each field of the documents, by document."""
    rows = connection.execute(
        "SELECT document_id, field_name, kind, skip_rule, accepted_values"
        " FROM gold_values WHERE document_id = ANY(%s)",
        (document_ids,),
    ).fetchall()
    by_document: dict[UUID, list[tuple[str, str, str | None, list[Any] | None]]] = {}
    for document_id, field_name, kind, skip_rule, accepted_values in rows:
        by_document.setdefault(document_id, []).append(
            (field_name, kind, skip_rule, accepted_values)
        )
    return by_document


def read_run(connection: psycopg.Connection[TupleRow], run_id: UUID) -> RunRow | None:
    """Reads a run's row, or None when there is no such run."""
    row = connection.execute(
        "SELECT id, config_name, config, git_commit, contract_list,"
        " cost_ceiling_usd, status, stop_reason, started_at, finished_at,"
        " trace_contract_text, parser_version, service AND closed_at IS NULL"
        " FROM runs WHERE id = %s",
        (run_id,),
    ).fetchone()
    if row is None:
        return None
    return RunRow(*row)


def read_extractions(
    connection: psycopg.Connection[TupleRow], run_id: UUID
) -> list[ExtractionRow]:
    """Reads every contract of a run, in file name order.

    A scanned-looking copy is named as the document it was drawn from, whose CUAD
    answers it has.
    """
    rows = connection.execute(
        f"SELECT extractions.id, documents.id, {CONTRACT_NAME}, status, record,"
        " (SELECT coalesce(jsonb_agg(model_outputs.record ORDER BY part), '[]')"
        "   FROM model_outputs"
        "   WHERE extraction_id = extractions.id AND kind = 'first'),"
        " parts,"
        " coalesce(failure_reason, (SELECT message FROM validation_issues"
        "   WHERE extraction_id = extractions.id"
        "   ORDER BY part, output_kind = 'repair' DESC, position LIMIT 1)),"
        " model, prompt_version, schema_version, from_cache, input_tokens,"
        " cached_input_tokens, output_tokens, cost_usd, coalesce(parse_seconds, 0),"
        " extract_seconds, total_seconds"
        " FROM extractions JOIN documents ON documents.id = extractions.document_id"
        f"{WITH_ORIGINALS} WHERE run_id = %s ORDER BY 3",
        (run_id,),
    ).fetchall()
    return [ExtractionRow(*row) for row in rows]


def read_outputs(
    connection: psycopg.Connection[TupleRow], run_id: UUID
) -> list[tuple[str, str, bool, bool, int, int, int, Decimal, float]]:
    """Reads every output of a run, as the rows of its result file."""
    rows = connection.execute(
        f"SELECT {CONTRACT_NAME}, kind, passed, model_outputs.from_cache,"
        " model_outputs.input_tokens, model_outputs.cached_input_tokens,"
        " model_outputs.output_tokens, model_outputs.cost_usd, seconds"
        " FROM model_outputs JOIN extractions ON extractions.id = extraction_id"
        " JOIN documents ON documents.id = document_id"
        f"{WITH_ORIGINALS} WHERE run_id = %s ORDER BY 1, part, kind",
        (run_id,),
    ).fetchall()
    return [
        (row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8])
        for row in rows
    ]


def read_problems(
    connection: psycopg.Connection[TupleRow], run_id: UUID
) -> list[tuple[str, str, str, str, str | None, str]]:
    """Reads every problem found in a run, as the rows of its result file.

    Those of a record merged from parts come last, as of the output kind "merged".
    Their messages are left out: they can quote the contract.
    """
    rows = connection.execute(
        f"SELECT {CONTRACT_NAME}, output_kind, layer, rule, field_name, severity"
        " FROM (SELECT extraction_id, part, output_kind, position, layer, rule,"
        "   field_name, severity FROM validation_issues"
        "  UNION ALL SELECT extraction_id, NULL, 'merged', position, layer, rule,"
        "   field_name, severity FROM merged_record_issues) AS issues"
        " JOIN extractions ON extractions.id = extraction_id"
        " JOIN documents ON documents.id = document_id"
        f"{WITH_ORIGINALS} WHERE run_id = %s"
        " ORDER BY 1, part NULLS LAST, output_kind, position",
        (run_id,),
    ).fetchall()
    return [(row[0], row[1], row[2], row[3], row[4], row[5]) for row in rows]


def replace_scores(
    connection: psycopg.Connection[TupleRow],
    run_id: UUID,
    rows: list[tuple[int, str, str, int, int, int, str | None]],
) -> None:
    """Writes the counts of every field of a run's extractions, replacing older ones.

    Args:
        connection: The database.
        run_id: The run whose scores are replaced, all at once.
        rows: Extraction, first or final answer, field, the three counts and the
            skip rule.
    """
    with connection.transaction(), connection.cursor() as cursor:
        cursor.execute(
            "DELETE FROM scores USING extractions"
            " WHERE extractions.id = scores.extraction_id AND extractions.run_id = %s",
            (run_id,),
        )
        with cursor.copy(
            "COPY scores (extraction_id, output, field_name, true_positives,"
            " false_positives, false_negatives, skip_rule) FROM STDIN"
        ) as copy:
            for row in rows:
                copy.write_row(row)


def read_scores(
    connection: psycopg.Connection[TupleRow], run_id: UUID, output: str
) -> list[tuple[str, str, int, int, int, str | None]]:
    """Reads the stored counts of a run: contract, field, the three counts, rule.

    Args:
        connection: The database.
        run_id: The run.
        output: "first" for the counts of the first answers, "final" for those of
            the answers the contracts ended with.
    """
    rows = connection.execute(
        f"SELECT {CONTRACT_NAME}, scores.field_name, true_positives,"
        " false_positives, false_negatives, skip_rule"
        " FROM scores JOIN extractions ON extractions.id = scores.extraction_id"
        " JOIN documents ON documents.id = extractions.document_id"
        f"{WITH_ORIGINALS} WHERE extractions.run_id = %s AND output = %s"
        " ORDER BY 1, 2",
        (run_id, output),
    ).fetchall()
    return [(row[0], row[1], row[2], row[3], row[4], row[5]) for row in rows]
