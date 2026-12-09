"""A worker: takes contracts from the job queue one at a time, until told to stop."""

import json
import logging
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import replace
from datetime import timedelta
from typing import TYPE_CHECKING
from uuid import UUID

import openai
import psycopg
from opentelemetry import trace
from opentelemetry.trace import Status, StatusCode
from psycopg.rows import TupleRow

from docintel.extraction.budget import Budget, CeilingReachedError
from docintel.extraction.client import ModelCallError, ModelClient
from docintel.extraction.page_pictures import TooManyPagesError
from docintel.extraction.prices import PRICES_PATH, read_prices
from docintel.parsing.parsers import parse_pdf, parser_version
from docintel.parsing.pdfium import count_pages
from docintel.pipeline import (
    DIRECT,
    NoTextError,
    RunHeld,
    count_parts,
    extract_contract,
    longest_job,
    longest_reading,
    run_config_from,
    text_parser,
)
from docintel.storage.documents import add_parsed_text, read_document
from docintel.storage.jobs import (
    MAX_ATTEMPTS,
    Job,
    JobLostError,
    claim_job,
    extend_job,
    give_up_abandoned,
    hold,
    mark_failed,
    mark_succeeded,
    return_job,
)
from docintel.storage.objects import get_object, put_object
from docintel.storage.runs import (
    StoredText,
    add_extraction,
    finish_run,
    read_stored_text,
)
from docintel.storage.scores import read_run

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client

# A job stays held this long after the worker's last heartbeat, so the contract
# of a worker that dies is taken by another within about two minutes.
LEASE = timedelta(minutes=2)
HEARTBEAT_SECONDS = 30.0
# How long a worker with nothing to do waits before it looks at the queue again.
IDLE_SECONDS = 2.0

tracer = trace.get_tracer(__name__)
logger = logging.getLogger(__name__)
# Lines that someone should look at: a job going round again, or given up on.
LEVELS = {
    "queued_again": logging.WARNING,
    "stopped": logging.WARNING,
    "lost": logging.WARNING,
    "failed": logging.ERROR,
}


def run_worker(
    connection: psycopg.Connection[TupleRow],
    heartbeat_connection: psycopg.Connection[TupleRow],
    s3_client: "S3Client",
    bucket: str,
    sdk_for: Callable[[str], openai.OpenAI],
    code_sha256: str,
    stop: threading.Event,
    scans: bool = False,
    on_job: Callable[[Job, str], None] = lambda job, outcome: None,
) -> None:
    """Takes one job at a time and works on it, until `stop` is set.

    The job held when `stop` is set is finished first.

    Args:
        connection: For the queue and the pipeline.
        heartbeat_connection: Only for the heartbeat, which runs while
            `connection` is busy with the job.
        s3_client: The object store.
        bucket: The bucket the texts and responses are in.
        sdk_for: Gives the model SDK for a provider's address.
        code_sha256: The hash of this worker's code; it takes only jobs of
            runs made from the same code.
        stop: Set to make the worker exit after the job it holds.
        scans: True for a worker with Docling, which takes only the jobs
            Docling reads.
        on_job: Told each job and how it ended.
    """
    runs: dict[UUID, RunHeld] = {}
    while not stop.is_set():
        give_up_abandoned(connection)
        job = claim_job(connection, LEASE, code_sha256, scans)
        if job is None:
            stop.wait(IDLE_SECONDS)
            continue
        # One trace for each attempt at a job, as a job's attempts may be made
        # by different workers.
        with tracer.start_as_current_span("contract") as span:
            span.set_attribute("openinference.span.kind", "CHAIN")
            span.set_attribute("docintel.run_id", str(job.run_id))
            span.set_attribute("docintel.job_id", str(job.id))
            span.set_attribute("docintel.attempt", job.attempt)
            span.set_attribute("docintel.document_id", str(job.document_id))
            try:
                outcome = work_on(
                    connection,
                    heartbeat_connection,
                    s3_client,
                    bucket,
                    sdk_for,
                    runs,
                    job,
                )
            except JobLostError:
                # Its time ran out and another worker took it, so that worker's
                # answer is the one kept.
                outcome = "lost"
                span.set_status(Status(StatusCode.ERROR, "another worker took it"))
            span.set_attribute("docintel.outcome", outcome)
            # Inside the span, so the line carries its trace id. No reason is
            # written: a provider's refusal can quote the contract.
            logger.log(
                LEVELS.get(outcome, logging.INFO),
                "Attempt ended: %s.",
                outcome,
                extra={
                    "run_id": str(job.run_id),
                    "job_id": str(job.id),
                    "attempt": job.attempt,
                    "document_id": str(job.document_id),
                },
            )
        on_job(job, outcome)


def work_on(
    connection: psycopg.Connection[TupleRow],
    heartbeat_connection: psycopg.Connection[TupleRow],
    s3_client: "S3Client",
    bucket: str,
    sdk_for: Callable[[str], openai.OpenAI],
    runs: dict[UUID, RunHeld],
    job: Job,
) -> str:
    """Runs the pipeline for the job's contract, and ends the job with the result.

    Returns:
        The extraction's status, or how the job ended without one:
        `queued_again`, `failed`, or `stopped` by the run's ceiling.

    Raises:
        JobLostError: The job was given up as abandoned while this worker had it.
    """
    run = read_run(connection, job.run_id)
    # A job's run cannot be removed while the job exists.
    assert run is not None
    held = runs.get(job.run_id)
    if held is None:
        config = run_config_from(run.config)
        prices = read_prices(PRICES_PATH, config.model.model)
        client = ModelClient(sdk_for(config.base_url), config.retry)
        budget = Budget(run.cost_ceiling_usd, prices)
        held = RunHeld(config, client, budget, run.trace_contract_text)
        runs[job.run_id] = held
    # A ceiling raised to carry on a stopped run counts from the next contract.
    held.budget.ceiling_usd = run.cost_ceiling_usd

    version = run.parser_version
    if job.parser is not None:
        # An upload is read by the parser chosen for it, not the configuration's.
        held = replace(held, config=replace(held.config, parser=job.parser))
        version = parser_version(job.parser)
    text_document = job.document_id
    if held.config.parser == DIRECT:
        # A scanned copy holds no text; its quotes are in the PDF it was drawn from.
        _, made_from = read_document(connection, job.document_id)
        if made_from is not None:
            text_document = made_from
    parser = text_parser(held.config.parser)
    stored = read_stored_text(connection, text_document, parser, version)
    reading = timedelta(0)
    if stored is None and job.parser is not None:
        reading, stored = read_upload(
            connection, heartbeat_connection, s3_client, bucket, job, job.parser
        )
    if stored is None:
        reason = f"no text read by {parser} {version}"
        return fail_attempt(connection, job, reason)
    # Counted before the heartbeat starts, as how long it may hold the job
    # depends on how many requests the contract takes.
    parts = count_parts(s3_client, bucket, held.config, stored)
    longest = reading + longest_job(held.config, parts)
    try:
        with heartbeat(heartbeat_connection, job, longest):
            extraction = extract_contract(
                connection, s3_client, bucket, held, job.document_id, stored
            )
    except ModelCallError as error:
        return fail_attempt(connection, job, str(error))
    except (TooManyPagesError, NoTextError) as error:
        return fail_attempt(connection, job, str(error), try_again=False)
    except CeilingReachedError as error:
        reason = f"the ceiling was reached: {error}"
        with connection.transaction():
            return_job(connection, job, reason)
            finish_run(connection, job.run_id, "stopped", reason)
        return "stopped"
    # Together, so a contract is never stored without its job ending, or the
    # other way round, and a worker that lost its job stores nothing.
    with tracer.start_as_current_span("store"), connection.transaction():
        mark_succeeded(connection, job)
        add_extraction(connection, job.run_id, extraction)
    return extraction.status


def read_upload(
    connection: psycopg.Connection[TupleRow],
    heartbeat_connection: psycopg.Connection[TupleRow],
    s3_client: "S3Client",
    bucket: str,
    job: Job,
    parser: str,
) -> tuple[timedelta, StoredText]:
    """Reads an uploaded PDF with the job's parser, and stores the text.

    Returns:
        The longest the reading may take, which the job's time limit counts,
        and where the text is stored.

    Raises:
        JobLostError: The job was given up as abandoned while this worker read it.
    """
    pdf_sha256, _ = read_document(connection, job.document_id)
    pdf = get_object(s3_client, bucket, pdf_sha256)
    longest = longest_reading(parser, count_pages(pdf))
    with (
        tracer.start_as_current_span("parse") as span,
        heartbeat(heartbeat_connection, job, longest),
    ):
        span.set_attribute("docintel.parser", parser)
        parsed = parse_pdf(parser, pdf)
        text_sha256 = put_object(s3_client, bucket, json.dumps(parsed.pages).encode())
    # While the job is held, so a worker that lost it stores nothing.
    with connection.transaction():
        hold(connection, job)
        add_parsed_text(
            connection,
            job.document_id,
            parsed.parser,
            parsed.parser_version,
            text_sha256,
            parsed.seconds,
        )
    stored = StoredText(
        document_id=job.document_id,
        text_sha256=text_sha256,
        parse_seconds=parsed.seconds,
    )
    return longest, stored


def fail_attempt(
    connection: psycopg.Connection[TupleRow],
    job: Job,
    reason: str,
    try_again: bool = True,
) -> str:
    """Ends the attempt without an answer, and says whether the job will run again.

    `try_again` is False for a failure that another attempt would only repeat.
    """
    trace.get_current_span().set_status(Status(StatusCode.ERROR, reason))
    mark_failed(connection, job, reason, try_again)
    if not try_again or job.attempt == MAX_ATTEMPTS:
        return "failed"
    return "queued_again"


@contextmanager
def heartbeat(
    connection: psycopg.Connection[TupleRow], job: Job, longest: timedelta
) -> Iterator[None]:
    """Keeps the job held while the block runs, from a thread of its own."""
    done = threading.Event()
    thread = threading.Thread(
        target=keep_held, args=(connection, job, longest, done), daemon=True
    )
    thread.start()
    try:
        yield
    finally:
        done.set()
        thread.join()


def keep_held(
    connection: psycopg.Connection[TupleRow],
    job: Job,
    longest: timedelta,
    done: threading.Event,
) -> None:
    """Extends the job at every heartbeat, until `done` is set or the job is lost."""
    while not done.wait(HEARTBEAT_SECONDS):
        if not extend_job(connection, job, LEASE, longest):
            return
