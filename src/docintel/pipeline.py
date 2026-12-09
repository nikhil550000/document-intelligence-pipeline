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
from uuid import UUID

import psycopg
from opentelemetry import trace
from opentelemetry.trace import Status, StatusCode
from psycopg.rows import TupleRow

from docintel.domain.problems import Problem, errors_in
from docintel.domain.record import SCHEMA_VERSION, ContractRecord
from docintel.extraction.budget import Budget
from docintel.extraction.client import (
    Completion,
    ModelCallError,
    ModelClient,
    RetrySettings,
    read_completion,
)
from docintel.extraction.merge import merge_records
from docintel.extraction.page_pictures import draw_pages
from docintel.extraction.prices import call_cost
from docintel.extraction.request import (
    ModelSettings,
    build_picture_request,
    build_repair_request,
    build_request,
    request_sha256,
)
from docintel.extraction.split import Part, split_contract
from docintel.parsing import docling, pdfium
from docintel.parsing.parsed_text import ParsedText
from docintel.parsing.parsers import PARSER_NAMES, parse_pdf, parser_version
from docintel.storage.documents import (
    add_document,
    add_parsed_text,
    has_parsed_text,
    read_document,
)
from docintel.storage.objects import get_object, put_object
from docintel.storage.runs import (
    Extraction,
    ModelOutput,
    StoredText,
    add_cached_response,
    find_cached_response,
)
from docintel.validation.consistency import check_consistency
from docintel.validation.grounding import check_grounding
from docintel.validation.repair import list_errors, no_answer
from docintel.validation.structure import check_structure

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client

tracer = trace.get_tracer(__name__)

PACKAGE_FOLDER = Path(__file__).parent

# Named as a run's parser: no parser, the model reads a picture of each page.
DIRECT = "direct"


class NoTextError(Exception):
    """The text holds no letter: nothing to send, and no retry can help."""


def hash_of_code(folder: Path, price_list: Path) -> str:
    """Hashes every file of the package and the price list, the same anywhere.

    The price list is in it because a worker prices each answer from its own copy:
    a worker built before a model's price was added must not take that model's run.
    Line endings are made the same first, because git writes them differently on
    Windows, and paths are sorted as text, because Windows sorts paths otherwise.
    """
    names = []
    for path in folder.rglob("*"):
        if path.is_file() and "__pycache__" not in path.parts:
            names.append(path.relative_to(folder).as_posix())
    files = []
    for name in sorted(names):
        files.append((name, folder / name))
    files.append(("price list", price_list))
    digest = hashlib.sha256()
    for name, path in files:
        content = path.read_bytes().replace(b"\r\n", b"\n")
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
    # The most tokens of one request: the prompt, the contract and the answer.
    context_window: int
    # The fewest bytes of contract text one of the model's tokens holds.
    bytes_per_token: float
    # A smaller limit on the contract's tokens in one request, or None.
    max_contract_tokens: int | None


@dataclass(frozen=True)
class RunHeld:
    """What a worker keeps for each run it has taken a job of."""

    config: RunConfig
    client: ModelClient
    # Each worker holds the ceiling for its own calls only.
    budget: Budget
    # Whether the traces carry the contracts' text and the model's answers.
    trace_contract_text: bool


def store_contract(
    connection: psycopg.Connection[TupleRow],
    s3_client: "S3Client",
    bucket: str,
    file_name: str,
    pdf: bytes,
    parser: str,
    made_from: UUID | None = None,
) -> ParsedText | None:
    """Stores a PDF and the text the named parser reads from it, with a row for each.

    `made_from` is the document a scanned-looking copy was drawn from.

    Returns:
        The text read, or None when this version of the parser had read the PDF
        before, in which case nothing is written.
    """
    sha256 = hashlib.sha256(pdf).hexdigest()
    if has_parsed_text(connection, sha256, parser, parser_version(parser)):
        return None

    # The files go first, so that no row ever names a file that is not stored.
    put_object(s3_client, bucket, pdf)
    parsed = parse_pdf(parser, pdf)
    text_sha256 = put_object(s3_client, bucket, json.dumps(parsed.pages).encode())
    with connection.transaction():
        document_id = add_document(connection, sha256, file_name, len(pdf), made_from)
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
    if config["parser"] not in PARSER_NAMES and config["parser"] != DIRECT:
        raise ValueError(f"no parser is named {config['parser']}")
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
        context_window=model["context_window"],
        bytes_per_token=model["bytes_per_token"],
        max_contract_tokens=config.get("max_contract_tokens"),
    )


def text_parser(parser: str) -> str:
    """The parser whose text a run's quotes are checked against.

    A run that sends pictures checks them against PDFium's text, the words the
    PDF itself holds, since the model read no text it could be checked against.
    """
    if parser == DIRECT:
        return pdfium.PARSER_NAME
    return parser


def longest_job(config: RunConfig, parts: int) -> timedelta:
    """The longest one contract can take, so a worker still on it past that is stuck.

    The case counted is every attempt at the model running to its time limit,
    with every wait between attempts, for the first answer and for its repair,
    in each of the contract's parts.
    """
    retry = config.retry
    seconds = retry.max_attempts * retry.timeout_seconds
    wait = retry.first_wait_seconds
    for _ in range(retry.max_attempts - 1):
        seconds += wait
        wait = wait * 2
    # The text is parsed before the run. Reading it and storing the answers take
    # well under a second; a minute leaves room for a slow database.
    return timedelta(seconds=parts * 2 * seconds + 60)


# The most seconds reading one page may take. Measured on this machine: Docling
# at most 33 seconds a scanned page, PDFium a hundredth of a second. Each is
# given about twice its slowest, and a minute to fetch the PDF and store the text.
SECONDS_PER_PAGE = {pdfium.PARSER_NAME: 1, docling.PARSER_NAME: 60}


def longest_reading(parser: str, pages: int) -> timedelta:
    """The longest reading an upload may take, which its job's time limit counts."""
    return timedelta(seconds=pages * SECONDS_PER_PAGE[parser] + 60)


def most_contract_tokens(config: RunConfig) -> int:
    """The most tokens of contract one request may hold, beside the prompt and answer.

    The prompt is counted as the bytes of a request with no contract in it, which
    counts a little more than the model reads: the request's keys and quoting.
    """
    empty_request = build_request(config.model, config.prompt_version, ())
    prompt_tokens = len(json.dumps(empty_request).encode()) / config.bytes_per_token
    most = int(config.context_window - prompt_tokens - config.model.max_tokens)
    if config.max_contract_tokens is not None:
        most = min(most, config.max_contract_tokens)
    return most


def split_text(config: RunConfig, pages: tuple[str, ...]) -> list[Part]:
    """Splits the contract's text into parts that each fit in one request."""
    return split_contract(pages, most_contract_tokens(config), config.bytes_per_token)


def count_parts(
    s3_client: "S3Client", bucket: str, config: RunConfig, stored: StoredText
) -> int:
    """Gives how many requests the contract takes: 1 unless its text is split."""
    if config.parser == DIRECT:
        return 1
    pages = tuple(json.loads(get_object(s3_client, bucket, stored.text_sha256)))
    return len(split_text(config, pages))


def extract_contract(
    connection: psycopg.Connection[TupleRow],
    s3_client: "S3Client",
    bucket: str,
    run: RunHeld,
    document_id: UUID,
    stored: StoredText,
) -> Extraction:
    """Asks the model for one contract's record, and returns what to store.

    A record with an error is sent back once, with its errors, to be repaired.
    A text too long for one request is split into parts, each answered, checked
    and repaired as a whole contract is; their records are merged, and the merged
    record is checked again.
    `stored` is the text its quotes are checked against, and also the text sent
    to the model, unless the run sends pictures.

    Raises:
        CeilingReachedError: The budget cannot cover the next attempt.
        ModelCallError: Every attempt at a part's first answer failed.
        TooManyPagesError: The run sends pictures, and the pages do not fit.
        NoTextError: The run sends text, and the parser read none.
    """
    start = time.perf_counter()
    with tracer.start_as_current_span("read text") as span:
        pages = tuple(json.loads(get_object(s3_client, bucket, stored.text_sha256)))
        span.set_attribute("docintel.parser", run.config.parser)
        span.set_attribute("docintel.text.pages", len(pages))
        span.set_attribute("docintel.text.characters", sum(map(len, pages)))
        span.set_attribute("docintel.parse_seconds", stored.parse_seconds)

    parse_seconds = stored.parse_seconds
    requests = []
    if run.config.parser == DIRECT:
        with tracer.start_as_current_span("draw pages") as span:
            pdf_sha256, _ = read_document(connection, document_id)
            pictures = draw_pages(get_object(s3_client, bucket, pdf_sha256))
            span.set_attribute("docintel.pictures", len(pictures))
        request = build_picture_request(
            run.config.model, run.config.prompt_version, pictures
        )
        # The pictures go in one request, whose quotes are checked against all the text.
        every_page = tuple(range(1, len(pages) + 1))
        requests.append((request, Part(pages, every_page, "section")))
        # Nothing is read before the run; drawing the pages is in the time below.
        parse_seconds = 0.0
    else:
        # A model given no text answers that the contract says nothing, and that
        # passes every check; a scan needs a parser with OCR, or a reviewer.
        if not has_letters(pages):
            raise NoTextError(
                f"no text to send: {run.config.parser} read no letter in the PDF,"
                " which needs a parser with OCR"
            )
        for part in split_text(run.config, pages):
            request = build_request(
                run.config.model, run.config.prompt_version, part.pages
            )
            requests.append((request, part))

    outputs_by_part = []
    for number, (request, part) in enumerate(requests, start=1):
        with tracer.start_as_current_span("part") as span:
            span.set_attribute("openinference.span.kind", "CHAIN")
            span.set_attribute("docintel.part", number)
            span.set_attribute("docintel.parts", len(requests))
            try:
                outputs_by_part.append(
                    answer_part(
                        connection, s3_client, bucket, run, number, request, part
                    )
                )
            except ModelCallError as error:
                if len(requests) == 1:
                    raise
                # The parts answered before are cached, so trying the contract
                # again pays only for this one and those after it.
                raise ModelCallError(
                    f"part {number} of {len(requests)}: {error}"
                ) from error

    outputs = []
    for part_outputs in outputs_by_part:
        outputs += part_outputs
    if len(outputs_by_part) == 1:
        record = kept_output(outputs).record
        status = status_of(outputs)
        merged_problems: list[Problem] = []
    else:
        record, merged_problems = merge_and_check(outputs_by_part, pages)
        status = merged_status(outputs_by_part, merged_problems)
    # A merged record is no one answer's; the first part's answer stands for it.
    kept = kept_output(outputs_by_part[0])
    return Extraction(
        document_id=document_id,
        status=status,
        record=record,
        outputs=outputs,
        parts=len(outputs_by_part),
        merged_problems=merged_problems,
        failure_reason=None,
        model=run.config.model.model,
        prompt_version=str(run.config.prompt_version),
        schema_version=SCHEMA_VERSION,
        request_sha256=kept.request_sha256,
        response_sha256=kept.response_sha256,
        from_cache=all(output.from_cache for output in outputs),
        input_tokens=sum(output.input_tokens for output in outputs),
        cached_input_tokens=sum(output.cached_input_tokens for output in outputs),
        output_tokens=sum(output.output_tokens for output in outputs),
        cost_usd=sum((output.cost_usd for output in outputs), Decimal(0)),
        parse_seconds=parse_seconds,
        extract_seconds=sum(output.seconds for output in outputs),
        total_seconds=parse_seconds + time.perf_counter() - start,
    )


def has_letters(pages: tuple[str, ...]) -> bool:
    """Says whether any page holds a letter."""
    return any(character.isalpha() for character in "".join(pages))


def status_of(outputs: list[ModelOutput]) -> str:
    """Gives the status a contract ends with, from its outputs in order."""
    if errors_in(outputs[-1].problems):
        return "needs_review"
    if len(outputs) == 1:
        return "valid"
    return "repaired"


def merged_status(
    outputs_by_part: list[list[ModelOutput]], merged_problems: list[Problem]
) -> str:
    """Gives the status of a merged record, which its own check decides."""
    if errors_in(merged_problems):
        return "needs_review"
    for outputs in outputs_by_part:
        if len(outputs) > 1:
            return "repaired"
    return "valid"


def kept_output(outputs: list[ModelOutput]) -> ModelOutput:
    """The last answer is the one kept, unless it did not load into a record."""
    if outputs[-1].record is None:
        return outputs[0]
    return outputs[-1]


def answer_part(
    connection: psycopg.Connection[TupleRow],
    s3_client: "S3Client",
    bucket: str,
    run: RunHeld,
    number: int,
    request: dict[str, Any],
    part: Part,
) -> list[ModelOutput]:
    """Gets the first answer for a part and, if it has an error, its repair.

    A contract that is not split is one part.

    Raises:
        CeilingReachedError: The budget cannot cover the next attempt.
        ModelCallError: Every attempt at the first answer failed.
    """
    first = ask_and_check(
        connection, s3_client, bucket, run, number, "first", request, part
    )
    outputs = [first]
    if errors_in(first.problems):
        with tracer.start_as_current_span("repair") as span:
            span.set_attribute("openinference.span.kind", "CHAIN")
            repair_request = build_repair_request(
                request,
                first.content,
                run.config.prompt_version,
                list_errors(first.problems),
            )
            try:
                repair = ask_and_check(
                    connection,
                    s3_client,
                    bucket,
                    run,
                    number,
                    "repair",
                    repair_request,
                    part,
                )
                outputs.append(repair)
            except ModelCallError as error:
                # The first answer is paid for, so it is kept, with the failure noted.
                first.problems.append(no_answer(str(error)))
                span.set_status(Status(StatusCode.ERROR, "the repair got no answer"))
    return outputs


def merge_and_check(
    outputs_by_part: list[list[ModelOutput]], pages: tuple[str, ...]
) -> tuple[ContractRecord | None, list[Problem]]:
    """Merges the parts' records, then checks the merged one against the whole text.

    No repair follows: an error found here sends the record to review.
    """
    records = []
    for outputs in outputs_by_part:
        records.append(kept_output(outputs).record)
    with tracer.start_as_current_span("merge") as span:
        merged, problems = merge_records(records)
        describe_problems(span, problems)
    if merged is None:
        return None, problems
    return merged, problems + check_record(merged, pages)


def ask_and_check(
    connection: psycopg.Connection[TupleRow],
    s3_client: "S3Client",
    bucket: str,
    run: RunHeld,
    part_number: int,
    kind: str,
    request: dict[str, Any],
    part: Part,
) -> ModelOutput:
    """Gets the model's answer to a request, and checks it against the part's text.

    A response received before for exactly this request is used again, so it
    costs nothing and never touches the budget. A new response is kept at once,
    so a paid answer is never lost.

    Raises:
        CeilingReachedError: The budget cannot cover the next attempt.
        ModelCallError: Every attempt at the model failed.
    """
    start = time.perf_counter()
    with tracer.start_as_current_span("extract") as span:
        spent_before = run.budget.spent_usd
        request_key = request_sha256(request)
        response_sha256 = find_cached_response(connection, request_key)
        from_cache = response_sha256 is not None
        if response_sha256 is not None:
            response = get_object(s3_client, bucket, response_sha256)
        else:
            response = run.client.complete(request, run.budget)
            response_sha256 = put_object(s3_client, bucket, response)
            add_cached_response(connection, request_key, response_sha256)
        completion = read_completion(response)
        # The list price of the answer, also when it came from the cache, so
        # that configurations compare on what their answers cost.
        cost = call_cost(
            run.budget.prices,
            completion.input_tokens,
            completion.cached_input_tokens,
            completion.output_tokens,
        )
        describe_extraction(span, run.config, completion, from_cache, cost)
        paid = run.budget.spent_usd - spent_before
        span.set_attribute("docintel.cost.paid_usd", float(paid))
        if run.trace_contract_text:
            span.set_attribute("input.value", json.dumps(request))
            span.set_attribute("input.mime_type", "application/json")
            span.set_attribute("output.value", completion.content)
            span.set_attribute("output.mime_type", "application/json")
    seconds = time.perf_counter() - start

    record, problems = check_output(completion, part.pages)
    if record is not None:
        on_contract_pages(record, part.page_numbers)
    return ModelOutput(
        part=part_number,
        kind=kind,
        content=completion.content,
        request_sha256=request_key,
        response_sha256=response_sha256,
        from_cache=from_cache,
        input_tokens=completion.input_tokens,
        cached_input_tokens=completion.cached_input_tokens,
        output_tokens=completion.output_tokens,
        cost_usd=cost,
        seconds=seconds,
        record=record,
        problems=problems,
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
    return loaded, check_record(loaded, pages)


def check_record(record: ContractRecord, pages: tuple[str, ...]) -> list[Problem]:
    """Checks that the answers agree and that every quote is in the text."""
    with tracer.start_as_current_span("check consistency") as span:
        inconsistent = check_consistency(record)
        describe_problems(span, inconsistent)
    with tracer.start_as_current_span("check grounding") as span:
        not_found = check_grounding(record, pages)
        describe_problems(span, not_found)
    return inconsistent + not_found


def on_contract_pages(record: ContractRecord, page_numbers: tuple[int, ...]) -> None:
    """Changes each quote's page from the part's own count to the contract's."""
    for field_name in ContractRecord.model_fields:
        for quote in getattr(record, field_name).evidence:
            if quote.page is not None:
                quote.page = page_numbers[quote.page - 1]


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
