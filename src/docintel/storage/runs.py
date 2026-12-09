"""Rows for a run, for each contract's extraction in it, and for the model's answers."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Any
from uuid import UUID

import psycopg
from psycopg.rows import TupleRow
from psycopg.types.json import Jsonb

from docintel.domain.problems import Problem, errors_in
from docintel.domain.record import (
    ClauseAnswer,
    ContractRecord,
    DateAnswer,
    DurationAnswer,
    ExpirationDateAnswer,
    PartiesAnswer,
    TextAnswer,
)
from docintel.domain.values import Perpetual
from docintel.storage.jobs import complete_run_if_ended


@dataclass(frozen=True)
class StoredText:
    """A stored document and where the text one parser version read from it is."""

    document_id: UUID
    text_sha256: str
    parse_seconds: float


@dataclass(frozen=True)
class ModelOutput:
    """One answer of the model for a contract, and what the checks found in it."""

    # The part of the contract it answers, counted from 1; 1 for a contract whole.
    part: int
    # "first", or "repair" for the answer to the errors of the first.
    kind: str
    # The answer itself. Not stored again: it is in the response.
    content: str
    request_sha256: str
    response_sha256: str
    from_cache: bool
    input_tokens: int
    cached_input_tokens: int
    output_tokens: int
    cost_usd: Decimal
    seconds: float
    record: ContractRecord | None
    problems: list[Problem]


@dataclass(frozen=True)
class Extraction:
    """What one contract gave in a run: a record, problems, or a failure.

    The hashes are those of the output whose record is kept, the first part's for
    a record merged from parts. The tokens, the cost and the seconds are those of
    every output together.
    """

    document_id: UUID
    status: str
    record: ContractRecord | None
    # None for a failure.
    outputs: list[ModelOutput]
    # How many parts the contract was answered in: 1 when it was sent whole, and
    # None for a failure, which has no record to have made from parts.
    parts: int | None
    # What the checks found in a record merged from parts; empty for one part.
    merged_problems: list[Problem]
    failure_reason: str | None
    model: str
    prompt_version: str
    schema_version: str
    request_sha256: str
    response_sha256: str | None
    from_cache: bool
    input_tokens: int
    cached_input_tokens: int
    output_tokens: int
    cost_usd: Decimal
    parse_seconds: float
    extract_seconds: float
    total_seconds: float


def find_stored_text(
    connection: psycopg.Connection[TupleRow],
    file_name: str,
    parser: str,
    parser_version: str,
) -> StoredText | None:
    """Finds CUAD's document with this PDF file name, and its text from this parser."""
    row = connection.execute(
        "SELECT documents.id, parsed_texts.text_sha256, parsed_texts.parse_seconds"
        " FROM documents JOIN parsed_texts ON parsed_texts.document_id = documents.id"
        " WHERE documents.file_name = %s AND documents.client_id IS NULL"
        " AND parsed_texts.parser = %s AND parsed_texts.parser_version = %s",
        (file_name, parser, parser_version),
    ).fetchone()
    if row is None:
        return None
    return StoredText(document_id=row[0], text_sha256=row[1], parse_seconds=row[2])


def read_stored_text(
    connection: psycopg.Connection[TupleRow],
    document_id: UUID,
    parser: str,
    parser_version: str,
) -> StoredText | None:
    """Finds where the text this parser version read from a document is."""
    row = connection.execute(
        "SELECT text_sha256, parse_seconds FROM parsed_texts"
        " WHERE document_id = %s AND parser = %s AND parser_version = %s",
        (document_id, parser, parser_version),
    ).fetchone()
    if row is None:
        return None
    return StoredText(document_id=document_id, text_sha256=row[0], parse_seconds=row[1])


def add_run(
    connection: psycopg.Connection[TupleRow],
    config_name: str,
    config: dict[str, Any],
    parser_version: str,
    git_commit: str,
    code_sha256: str,
    contract_list: str,
    cost_ceiling_usd: Decimal,
    trace_contract_text: bool,
    service: bool = False,
) -> UUID:
    """Writes the row of a run that is starting, and returns its id.

    A `service` run answers uploads and stays open until it is closed.

    Raises:
        psycopg.errors.UniqueViolation: It is a service run, and one is open.
    """
    row = connection.execute(
        "INSERT INTO runs (config_name, config, parser_version, git_commit,"
        " code_sha256, contract_list, cost_ceiling_usd, trace_contract_text,"
        " service) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id",
        (
            config_name,
            Jsonb(config),
            parser_version,
            git_commit,
            code_sha256,
            contract_list,
            cost_ceiling_usd,
            trace_contract_text,
            service,
        ),
    ).fetchone()
    # INSERT ... RETURNING gives one row.
    assert row is not None
    run_id: UUID = row[0]
    return run_id


def finish_run(
    connection: psycopg.Connection[TupleRow],
    run_id: UUID,
    status: str,
    stop_reason: str | None,
) -> None:
    """Marks a run complete, or stopped with the reason."""
    connection.execute(
        "UPDATE runs SET status = %s, stop_reason = %s, finished_at = now()"
        " WHERE id = %s",
        (status, stop_reason, run_id),
    )


def close_service_run(connection: psycopg.Connection[TupleRow]) -> UUID | None:
    """Closes the open service run, or returns None when none is open.

    It takes no more uploads; the jobs it holds are still done, and it is
    complete when the last of them ends.
    """
    with connection.transaction():
        row = connection.execute(
            "UPDATE runs SET closed_at = now()"
            " WHERE service AND closed_at IS NULL RETURNING id"
        ).fetchone()
        if row is None:
            return None
        run_id: UUID = row[0]
        complete_run_if_ended(connection, run_id)
    return run_id


def resume_run(
    connection: psycopg.Connection[TupleRow], run_id: UUID, ceiling_usd: Decimal
) -> None:
    """Gives a run a new ceiling, and lets a run stopped by its old one go on."""
    connection.execute(
        "UPDATE runs SET cost_ceiling_usd = %s, status = 'running',"
        " stop_reason = NULL, finished_at = NULL"
        " WHERE id = %s AND status IN ('running', 'stopped')",
        (ceiling_usd, run_id),
    )


def find_cached_response(
    connection: psycopg.Connection[TupleRow], request_sha256: str
) -> str | None:
    """Returns the hash of a response already received for this exact request."""
    row = connection.execute(
        "SELECT response_sha256 FROM cached_responses WHERE request_sha256 = %s",
        (request_sha256,),
    ).fetchone()
    if row is None:
        return None
    response_sha256: str = row[0]
    return response_sha256


def add_cached_response(
    connection: psycopg.Connection[TupleRow], request_sha256: str, response_sha256: str
) -> None:
    """Lets the response be found from now on by the request that got it."""
    # Two workers can send the same request at once; the first answer is kept.
    connection.execute(
        "INSERT INTO cached_responses (request_sha256, response_sha256)"
        " VALUES (%s, %s) ON CONFLICT DO NOTHING",
        (request_sha256, response_sha256),
    )


def add_extraction(
    connection: psycopg.Connection[TupleRow], run_id: UUID, extraction: Extraction
) -> int:
    """Writes the extraction with its field values and outputs, all at once."""
    with connection.transaction():
        row = connection.execute(
            "INSERT INTO extractions (run_id, document_id, status, record, parts,"
            " failure_reason, model, prompt_version, schema_version, request_sha256,"
            " response_sha256, from_cache, input_tokens, cached_input_tokens,"
            " output_tokens, cost_usd, parse_seconds, extract_seconds, total_seconds)"
            " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,"
            " %s, %s, %s) RETURNING id",
            (
                run_id,
                extraction.document_id,
                extraction.status,
                record_as_json(extraction.record),
                extraction.parts,
                extraction.failure_reason,
                extraction.model,
                extraction.prompt_version,
                extraction.schema_version,
                extraction.request_sha256,
                extraction.response_sha256,
                extraction.from_cache,
                extraction.input_tokens,
                extraction.cached_input_tokens,
                extraction.output_tokens,
                extraction.cost_usd,
                extraction.parse_seconds,
                extraction.extract_seconds,
                extraction.total_seconds,
            ),
        ).fetchone()
        # INSERT ... RETURNING gives one row.
        assert row is not None
        extraction_id: int = row[0]
        if extraction.record is not None:
            add_field_values(connection, extraction_id, extraction.record)
        for output in extraction.outputs:
            add_output(connection, extraction_id, output)
        for position, problem in enumerate(extraction.merged_problems):
            connection.execute(
                "INSERT INTO merged_record_issues (extraction_id, position, layer,"
                " rule, field_name, message, severity)"
                " VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (
                    extraction_id,
                    position,
                    problem.layer,
                    problem.rule,
                    problem.field,
                    problem.message,
                    problem.severity.value,
                ),
            )
    return extraction_id


def record_as_json(record: ContractRecord | None) -> Jsonb | None:
    """Gives the record in the form a column of JSON takes."""
    if record is None:
        return None
    return Jsonb(record.model_dump(mode="json"))


def add_output(
    connection: psycopg.Connection[TupleRow], extraction_id: int, output: ModelOutput
) -> None:
    """Writes one output of the model, and the problems found in it."""
    connection.execute(
        "INSERT INTO model_outputs (extraction_id, part, kind, request_sha256,"
        " response_sha256, from_cache, input_tokens, cached_input_tokens,"
        " output_tokens, cost_usd, seconds, record, passed)"
        " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        (
            extraction_id,
            output.part,
            output.kind,
            output.request_sha256,
            output.response_sha256,
            output.from_cache,
            output.input_tokens,
            output.cached_input_tokens,
            output.output_tokens,
            output.cost_usd,
            output.seconds,
            record_as_json(output.record),
            not errors_in(output.problems),
        ),
    )
    for position, problem in enumerate(output.problems):
        connection.execute(
            "INSERT INTO validation_issues (extraction_id, part, output_kind,"
            " position, layer, rule, field_name, message, severity)"
            " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (
                extraction_id,
                output.part,
                output.kind,
                position,
                problem.layer,
                problem.rule,
                problem.field,
                problem.message,
                problem.severity.value,
            ),
        )


def add_field_values(
    connection: psycopg.Connection[TupleRow],
    extraction_id: int,
    record: ContractRecord,
) -> None:
    """Writes one row per field, with the answer in the column of its type."""
    rows = []
    for field_name in ContractRecord.model_fields:
        answer = getattr(record, field_name)
        values: dict[str, Any] = {
            "present": None,
            "date_value": None,
            "perpetual": None,
            "duration_amount": None,
            "duration_unit": None,
            "text_value": None,
            "party_names": None,
        }
        if isinstance(answer, ClauseAnswer):
            values["present"] = answer.present
        elif isinstance(answer, PartiesAnswer):
            values["party_names"] = answer.names
        elif isinstance(answer, TextAnswer):
            values["text_value"] = answer.value
        elif isinstance(answer, DateAnswer):
            values["date_value"] = answer.value
        elif isinstance(answer, ExpirationDateAnswer):
            if answer.value is Perpetual.PERPETUAL:
                values["perpetual"] = True
            else:
                values["date_value"] = answer.value
        elif isinstance(answer, DurationAnswer) and answer.value is not None:
            values["duration_amount"] = answer.value.amount
            values["duration_unit"] = answer.value.unit.value
        evidence = answer.model_dump(mode="json")["evidence"]
        rows.append(
            (
                extraction_id,
                field_name,
                values["present"],
                values["date_value"],
                values["perpetual"],
                values["duration_amount"],
                values["duration_unit"],
                values["text_value"],
                values["party_names"],
                Jsonb(evidence),
            )
        )
    # One COPY for the 41 rows: on this machine every statement costs a round trip.
    with (
        connection.cursor() as cursor,
        cursor.copy(
            "COPY field_values (extraction_id, field_name, present, date_value,"
            " perpetual, duration_amount, duration_unit, text_value, party_names,"
            " evidence) FROM STDIN"
        ) as copy,
    ):
        for row in rows:
            copy.write_row(row)
