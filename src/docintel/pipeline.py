"""Runs the stages of the pipeline in order for one contract."""

import hashlib
import json
import time
import tomllib
from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING, Any

import psycopg
from opentelemetry import trace
from psycopg.rows import TupleRow

from docintel.domain.problems import Problem, errors_in
from docintel.domain.record import SCHEMA_VERSION, ContractRecord
from docintel.extraction.budget import Budget
from docintel.extraction.client import (
    Completion,
    ModelClient,
    RetrySettings,
    read_completion,
)
from docintel.extraction.prices import call_cost
from docintel.extraction.request import ModelSettings, build_request, request_sha256
from docintel.parsing.parsed_text import ParsedText
from docintel.parsing.pdfium import PARSER_NAME, PARSER_VERSION, parse_pdf
from docintel.storage.documents import add_document, add_parsed_text, has_parsed_text
from docintel.storage.objects import get_object, put_object
from docintel.storage.runs import (
    Extraction,
    StoredText,
    add_cached_response,
    find_cached_response,
)
from docintel.validation.consistency import check_consistency
from docintel.validation.grounding import check_grounding
from docintel.validation.structure import check_structure

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client

tracer = trace.get_tracer(__name__)

PACKAGE_FOLDER = Path(__file__).parent


def hash_of_code(folder: Path) -> str:
    """Hashes every file of the package, so the same code gives the same hash anywhere.

    Line endings are made the same first, because git writes them differently on
    Windows, and paths are sorted as text, because Windows sorts paths otherwise.
    """
    names = []
    for path in folder.rglob("*"):
        if path.is_file() and "__pycache__" not in path.parts:
            names.append(path.relative_to(folder).as_posix())
    digest = hashlib.sha256()
    for name in sorted(names):
        content = (folder / name).read_bytes().replace(b"\r\n", b"\n")
        # The lengths keep one file's end from passing for the next one's start.
        digest.update(f"{name}\0{len(content)}\0".encode())
        digest.update(content)
    return digest.hexdigest()


@dataclass(frozen=True)
class RunConfig:
    """What a run does to each contract, read from one configuration file."""

    parser: str
    prompt_version: int
    base_url: str
    model: ModelSettings
    retry: RetrySettings


def store_contract(
    connection: psycopg.Connection[TupleRow],
    s3_client: "S3Client",
    bucket: str,
    file_name: str,
    pdf: bytes,
) -> ParsedText | None:
    """Stores a PDF and the text PDFium reads from it, with a row for each.

    Returns:
        The text read, or None when this version of the parser had read the PDF
        before, in which case nothing is written.
    """
    sha256 = hashlib.sha256(pdf).hexdigest()
    if has_parsed_text(connection, sha256, PARSER_NAME, PARSER_VERSION):
        return None

    # The files go first, so that no row ever names a file that is not stored.
    put_object(s3_client, bucket, pdf)
    parsed = parse_pdf(pdf)
    text_sha256 = put_object(s3_client, bucket, json.dumps(parsed.pages).encode())
    with connection.transaction():
        document_id = add_document(connection, sha256, file_name, len(pdf))
        add_parsed_text(
            connection,
            document_id,
            parsed.parser,
            parsed.parser_version,
            text_sha256,
            parsed.seconds,
        )
    return parsed


def read_run_config(path: Path) -> tuple[RunConfig, dict[str, Any]]:
    """Reads a run configuration, and returns it also as read, to be stored.

    Raises:
        ValueError: The configuration names a parser that is not built.
    """
    with path.open("rb") as file:
        config = tomllib.load(file)
    return run_config_from(config), config


def run_config_from(config: dict[str, Any]) -> RunConfig:
    """Reads a run configuration as stored with its run.

    Raises:
        ValueError: The configuration names a parser that is not built.
    """
    if config["parser"] != PARSER_NAME:
        raise ValueError(f"the only parser so far is {PARSER_NAME}: {config['parser']}")
    model = config["model"]
    retries = config["retries"]
    return RunConfig(
        parser=config["parser"],
        prompt_version=config["prompt_version"],
        base_url=model["base_url"],
        model=ModelSettings(
            model=model["name"],
            max_tokens=model["max_tokens"],
            reasoning_effort=model["reasoning_effort"],
        ),
        retry=RetrySettings(
            timeout_seconds=retries["timeout_seconds"],
            max_attempts=retries["max_attempts"],
            first_wait_seconds=retries["first_wait_seconds"],
        ),
    )


def longest_job(config: RunConfig) -> timedelta:
    """The longest one contract can take, so a worker still on it past that is stuck.

    The case counted is every attempt at the model running to its time limit,
    with every wait between attempts.
    """
    retry = config.retry
    seconds = retry.max_attempts * retry.timeout_seconds
    wait = retry.first_wait_seconds
    for _ in range(retry.max_attempts - 1):
        seconds += wait
        wait = wait * 2
    # The text is parsed before the run. Reading it and storing the answer take
    # well under a second; a minute leaves room for a slow database.
    seconds += 60
    return timedelta(seconds=seconds)


def extract_contract(
    connection: psycopg.Connection[TupleRow],
    s3_client: "S3Client",
    bucket: str,
    config: RunConfig,
    stored: StoredText,
    client: ModelClient,
    budget: Budget,
    trace_contract_text: bool,
) -> Extraction:
    """Asks the model for one contract's record, and returns what to store.

    A response received before for exactly this request is used again, so it
    costs nothing and never touches the budget. A new response is kept at once,
    so a paid answer is never lost.

    Raises:
        CeilingReachedError: The budget cannot cover the next attempt.
        ModelCallError: Every attempt at the model failed.
    """
    start = time.perf_counter()
    with tracer.start_as_current_span("read text") as span:
        pages = tuple(json.loads(get_object(s3_client, bucket, stored.text_sha256)))
        span.set_attribute("docintel.parser", config.parser)
        span.set_attribute("docintel.text.pages", len(pages))
        span.set_attribute("docintel.text.characters", sum(map(len, pages)))
        span.set_attribute("docintel.parse_seconds", stored.parse_seconds)

    with tracer.start_as_current_span("extract") as span:
        spent_before = budget.spent_usd
        request = build_request(config.model, config.prompt_version, pages)
        request_key = request_sha256(request)
        response_sha256 = find_cached_response(connection, request_key)
        from_cache = response_sha256 is not None
        if response_sha256 is not None:
            response = get_object(s3_client, bucket, response_sha256)
        else:
            response = client.complete(request, budget)
            response_sha256 = put_object(s3_client, bucket, response)
            add_cached_response(connection, request_key, response_sha256)
        completion = read_completion(response)
        # The list price of the answer, also when it came from the cache, so
        # that configurations compare on what their answers cost.
        cost = call_cost(
            budget.prices,
            completion.input_tokens,
            completion.cached_input_tokens,
            completion.output_tokens,
        )
        describe_extraction(span, config, completion, from_cache, cost)
        span.set_attribute(
            "docintel.cost.paid_usd", float(budget.spent_usd - spent_before)
        )
        if trace_contract_text:
            span.set_attribute("input.value", json.dumps(request))
            span.set_attribute("input.mime_type", "application/json")
            span.set_attribute("output.value", completion.content)
            span.set_attribute("output.mime_type", "application/json")
    extract_seconds = time.perf_counter() - start

    record, problems = check_output(completion, pages)
    status = "valid"
    if errors_in(problems):
        status = "needs_review"
    return Extraction(
        document_id=stored.document_id,
        status=status,
        record=record,
        problems=problems,
        failure_reason=None,
        model=config.model.model,
        prompt_version=str(config.prompt_version),
        schema_version=SCHEMA_VERSION,
        request_sha256=request_key,
        response_sha256=response_sha256,
        from_cache=from_cache,
        input_tokens=completion.input_tokens,
        cached_input_tokens=completion.cached_input_tokens,
        output_tokens=completion.output_tokens,
        cost_usd=cost,
        parse_seconds=stored.parse_seconds,
        extract_seconds=extract_seconds,
        total_seconds=stored.parse_seconds + time.perf_counter() - start,
    )


def check_output(
    completion: Completion, pages: tuple[str, ...]
) -> tuple[ContractRecord | None, list[Problem]]:
    """Makes the three checks in order, and returns the record and every problem.

    Output that does not load has no record, so the other two have nothing to check.
    """
    with tracer.start_as_current_span("check structure") as span:
        loaded = check_structure(completion.content, completion.cut_off)
        if isinstance(loaded, list):
            describe_problems(span, loaded)
            return None, loaded
        describe_problems(span, [])
    with tracer.start_as_current_span("check consistency") as span:
        inconsistent = check_consistency(loaded)
        describe_problems(span, inconsistent)
    with tracer.start_as_current_span("check grounding") as span:
        not_found = check_grounding(loaded, pages)
        describe_problems(span, not_found)
    return loaded, inconsistent + not_found


def describe_problems(span: trace.Span, problems: list[Problem]) -> None:
    """Names the problems on the span. No messages, as they can quote the contract."""
    names = []
    for problem in problems:
        names.append(f"{problem.field}: {problem.rule}")
    span.set_attribute("docintel.problems", names)


def describe_extraction(
    span: trace.Span,
    config: RunConfig,
    completion: Completion,
    from_cache: bool,
    cost_usd: Decimal,
) -> None:
    """Writes the model's answer on the span under the names Phoenix reads."""
    span.set_attribute("openinference.span.kind", "LLM")
    span.set_attribute("llm.model_name", config.model.model)
    span.set_attribute("llm.token_count.prompt", completion.input_tokens)
    span.set_attribute(
        "llm.token_count.prompt_details.cache_read", completion.cached_input_tokens
    )
    span.set_attribute("llm.token_count.completion", completion.output_tokens)
    span.set_attribute(
        "llm.token_count.total", completion.input_tokens + completion.output_tokens
    )
    span.set_attribute("llm.cost.total", float(cost_usd))
    span.set_attribute("docintel.prompt_version", config.prompt_version)
    span.set_attribute("docintel.from_cache", from_cache)
