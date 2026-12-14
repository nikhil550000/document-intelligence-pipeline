"""The `docintel` command-line entry point."""

import hashlib
import logging
import os
import signal
import subprocess
import threading
import time
from collections import Counter
from datetime import UTC
from decimal import Decimal
from importlib.metadata import PackageNotFoundError
from pathlib import Path
from uuid import UUID

import duckdb
import httpx2
import psycopg
import typer
import uvicorn
from opentelemetry import trace

from docintel.api.app import make_app
from docintel.config import Settings
from docintel.domain.fields import ALL_FIELDS, NON_CLAUSE_FIELDS
from docintel.evaluation.agreement import RunTotals, compare_records, write_agreement
from docintel.evaluation.cascade import combine, write_cascades
from docintel.evaluation.comparison import decide, read_run_result, write_comparison
from docintel.evaluation.contracts import LEFT_OUT, PDF_FOLDER, find_contract_pdfs
from docintel.evaluation.cuad import MASTER_CLAUSES_PATH, load_cuad_answers
from docintel.evaluation.cuad_gold import (
    CUAD_HAS_NOTHING,
    SCORED,
    count_scored_and_skipped,
    read_gold_answers,
)
from docintel.evaluation.dataset import ensure_dataset
from docintel.evaluation.gold import GoldAnswer, SkipRule
from docintel.evaluation.report import (
    ContractResult,
    compute_report,
    export_run,
    intervals_from_files,
    summary_lines,
    write_report,
)
from docintel.evaluation.shortlist import make_shortlist, write_shortlist
from docintel.evaluation.splits import (
    DEV_SIZE,
    E1_SIZE,
    MIN_POSITIVES_IN_DEV,
    SMOKE_SIZE,
    SPLIT_SEED,
    count_positives,
    find_positive_contracts,
    read_list,
    split_contracts,
    write_lists,
)
from docintel.evaluation.stored_gold import (
    answers_of_record,
    gold_rows,
    read_gold_row,
    score_rows,
)
from docintel.evaluation.validation_report import (
    compute_validation,
    validation_lines,
)
from docintel.extraction.client import make_sdk
from docintel.extraction.merge import merge_stored_records
from docintel.extraction.prices import PRICES_PATH, read_price_list, read_prices
from docintel.importing import KeyRefusedError, count_submissions, import_folder
from docintel.parsing import pdfium
from docintel.parsing.parsers import parser_version
from docintel.parsing.scanned_copy import SETTINGS, make_scanned_copy
from docintel.pipeline import (
    PACKAGE_FOLDER,
    count_parts,
    hash_of_code,
    read_run_config,
    store_contract,
    text_parser,
)
from docintel.storage.clients import (
    add_client,
    create_key,
    list_keys,
    read_client_id,
    revoke_key,
)
from docintel.storage.jobs import add_jobs, read_ended_jobs
from docintel.storage.migrations import MIGRATIONS_FOLDER, apply_migrations
from docintel.storage.objects import make_s3_client
from docintel.storage.runs import (
    add_run,
    close_service_run,
    find_stored_text,
    resume_run,
)
from docintel.storage.scores import (
    ExtractionRow,
    read_extractions,
    read_gold_values,
    read_outputs,
    read_problems,
    read_run,
    read_scores,
    replace_gold_values,
    replace_scores,
)
from docintel.telemetry import (
    PhoenixError,
    log_as_json,
    make_tracer_provider,
    write_prices,
)
from docintel.worker import run_worker

DATA_FOLDER = Path("data")
SCANNED_FOLDER = DATA_FOLDER / "scanned"
# A list name with this ending stands for the scanned copies of the list's contracts.
SCANNED = "-scanned"
CONFIG_FOLDER = Path("configs")
# The contract list of the service run: what clients upload.
UPLOADS = "uploads"
REPORTS_FOLDER = Path("reports")

app = typer.Typer(help="Extract structured records from contracts.")
data_app = typer.Typer(help="Manage the CUAD dataset.")
app.add_typer(data_app, name="data")
database_app = typer.Typer(help="Manage the database.")
app.add_typer(database_app, name="db")
phoenix_app = typer.Typer(help="Manage Phoenix, where the traces go.")
app.add_typer(phoenix_app, name="phoenix")
client_app = typer.Typer(help="Manage the clients of the API.")
app.add_typer(client_app, name="client")
key_app = typer.Typer(help="Manage the keys clients call the API with.")
app.add_typer(key_app, name="key")
service_app = typer.Typer(help="Manage the run that answers uploads.")
app.add_typer(service_app, name="service")


def scanned_file_name(file_name: str) -> str:
    """Names the scanned-looking copy of a contract's PDF."""
    return f"{Path(file_name).stem} scanned.pdf"


def contract_pdfs(contracts: str) -> dict[str, Path]:
    """Finds the PDF of each contract of a list, by its CUAD answer row.

    For `dev-scanned` and the like, the PDFs are the copies `data scan` made.

    Raises:
        typer.Exit: A copy has not been made.
    """
    if not contracts.endswith(SCANNED):
        return find_contract_pdfs(PDF_FOLDER, read_list(CONFIG_FOLDER, contracts))
    original_list = contracts.removesuffix(SCANNED)
    originals = find_contract_pdfs(PDF_FOLDER, read_list(CONFIG_FOLDER, original_list))
    copies = {}
    for row_name, path in originals.items():
        copy_path = SCANNED_FOLDER / scanned_file_name(path.name)
        if not copy_path.exists():
            typer.echo(
                f"{copy_path} is not made. Run: docintel data scan"
                f" --contracts {original_list}"
            )
            raise typer.Exit(code=1)
        copies[row_name] = copy_path
    return copies


def echo_left_out() -> None:
    """Prints the answer rows left out of every list, each with its reason."""
    typer.echo(f"Left out of every list: {len(LEFT_OUT)}")
    for row_name, reason in LEFT_OUT.items():
        typer.echo(f"  {row_name}: {reason}")


@data_app.command("download")
def download() -> None:
    """Download the CUAD dataset into data/, check it and unpack it."""
    did_something = ensure_dataset(DATA_FOLDER)
    if did_something:
        typer.echo(f"Dataset is ready in {DATA_FOLDER}, MD5 checked.")
    else:
        typer.echo("Nothing to do: the dataset is already downloaded and unpacked.")


@data_app.command("split")
def split() -> None:
    """Write the dev, test, smoke and e1 lists to configs/ and show positive counts."""
    answers = load_cuad_answers(MASTER_CLAUSES_PATH)
    positives_by_field = find_positive_contracts(answers)
    splits = split_contracts(
        list(answers),
        positives_by_field,
        SPLIT_SEED,
        DEV_SIZE,
        SMOKE_SIZE,
        E1_SIZE,
        MIN_POSITIVES_IN_DEV,
        set(LEFT_OUT),
    )
    write_lists(splits, CONFIG_FOLDER)
    typer.echo(
        f"Wrote {len(splits.dev)} dev, {len(splits.test)} test, "
        f"{len(splits.smoke)} smoke and {len(splits.e1)} e1 contracts to"
        f" {CONFIG_FOLDER}."
    )
    echo_left_out()

    dev_counts = count_positives(positives_by_field, splits.dev)
    test_counts = count_positives(positives_by_field, splits.test)
    typer.echo("")
    typer.echo(f"{'Clause field':<45}{'dev':>5}{'test':>6}")
    for field_name, dev_count in dev_counts.items():
        typer.echo(f"{field_name:<45}{dev_count:>5}{test_counts[field_name]:>6}")

    fields_under_minimum = []
    for field_name, dev_count in dev_counts.items():
        if dev_count < MIN_POSITIVES_IN_DEV:
            fields_under_minimum.append(field_name)
    typer.echo("")
    if fields_under_minimum:
        typer.echo(
            f"Under {MIN_POSITIVES_IN_DEV} in dev: {', '.join(fields_under_minimum)}"
        )
    else:
        typer.echo(f"Every clause field has at least {MIN_POSITIVES_IN_DEV} in dev.")


@data_app.command("answers")
def answer_counts() -> None:
    """Show, per field, how many contracts are scored, skipped by rule, or empty."""
    gold_answers = read_gold_answers(load_cuad_answers(MASTER_CLAUSES_PATH))
    lists = {
        "all": list(gold_answers),
        "dev": read_list(CONFIG_FOLDER, "dev"),
        "test": read_list(CONFIG_FOLDER, "test"),
    }
    counts_by_list = {}
    for list_name, contracts in lists.items():
        counts_by_list[list_name] = count_scored_and_skipped(gold_answers, contracts)

    kinds_and_labels = [(SCORED, SCORED)]
    for rule in SkipRule:
        kinds_and_labels.append((rule.value, f"skipped: {rule.value}"))
    kinds_and_labels.append((CUAD_HAS_NOTHING, CUAD_HAS_NOTHING))

    left_out_count = len(lists["all"]) - len(lists["dev"]) - len(lists["test"])
    typer.echo(
        f"{len(lists['all'])} contracts: {len(lists['dev'])} in dev, "
        f"{len(lists['test'])} in test, {left_out_count} left out of both. "
        "Clause fields are never skipped."
    )
    typer.echo("")
    typer.echo(f"{'Field':<29}{'Answer':<35}{'all':>5}{'dev':>5}{'test':>6}")
    for field in NON_CLAUSE_FIELDS:
        for kind, label in kinds_and_labels:
            counts = []
            for list_name in lists:
                counts.append(counts_by_list[list_name][field.name][kind])
            # A row of zeros would only hide the rows that say something.
            if counts[0] == 0:
                continue
            all_count, dev_count, test_count = counts
            typer.echo(
                f"{field.name:<29}{label:<35}{all_count:>5}{dev_count:>5}"
                f"{test_count:>6}"
            )


@data_app.command("store")
def store(
    parser: str = typer.Option("pdfium", help="The parser that reads the text."),
    contracts: str | None = typer.Option(
        None, help="Only the contracts of this list: smoke, dev, dev-scanned..."
    ),
) -> None:
    """Store each contract's PDF and its text, read page by page, with their rows."""
    settings = Settings()
    # Every row must find its PDF before anything is stored.
    if contracts is None:
        row_names = list(load_cuad_answers(MASTER_CLAUSES_PATH))
        pdfs_by_row = find_contract_pdfs(PDF_FOLDER, row_names)
    else:
        pdfs_by_row = contract_pdfs(contracts)
    typer.echo(f"All {len(pdfs_by_row)} answer rows found their PDF.")
    echo_left_out()
    version = installed_parser_version(parser)

    s3_client = make_s3_client(settings)
    stored = 0
    stored_before = 0
    pages = 0
    pages_without_text = 0
    parse_seconds = 0.0
    database_url = settings.database_url.get_secret_value()
    with psycopg.connect(database_url, autocommit=True) as connection:
        for row_name, pdf_path in pdfs_by_row.items():
            if row_name in LEFT_OUT:
                continue
            parsed = store_contract(
                connection,
                s3_client,
                settings.s3_bucket,
                pdf_path.name,
                pdf_path.read_bytes(),
                parser,
            )
            if parsed is None:
                stored_before += 1
                continue
            stored += 1
            pages += len(parsed.pages)
            parse_seconds += parsed.seconds
            # A blank page is a correct reading; a page that is only a picture is
            # text this parser cannot see. Both are listed for a person to judge.
            empty_page_numbers = []
            for page_number, text in enumerate(parsed.pages, start=1):
                if not text.strip():
                    empty_page_numbers.append(str(page_number))
            if empty_page_numbers:
                pages_without_text += len(empty_page_numbers)
                # Worded so that a single page number is not read as a count.
                page_word = "pages"
                if len(empty_page_numbers) == 1:
                    page_word = "page"
                typer.echo(
                    f"  {pdf_path.name}: no text on {page_word} "
                    f"{', '.join(empty_page_numbers)}"
                )

    typer.echo(
        f"Stored {stored} contracts: {pages:,} pages, {pages_without_text} of them "
        f"without text. {stored_before} were stored before."
    )
    if stored:
        typer.echo(
            f"Read by {version} in {parse_seconds:,.0f} seconds:"
            f" {parse_seconds / stored:.1f} per contract,"
            f" {parse_seconds / pages:.2f} per page."
        )


@data_app.command("scan")
def scan(
    contracts: str = typer.Option(help="The list whose contracts are copied."),
) -> None:
    """Make a scanned-looking copy of each contract of a list, and store it."""
    settings = Settings()
    pdfs_by_row = contract_pdfs(contracts)
    SCANNED_FOLDER.mkdir(parents=True, exist_ok=True)
    s3_client = make_s3_client(settings)
    stored_before = 0
    pages = 0
    pages_with_text = 0
    database_url = settings.database_url.get_secret_value()
    with psycopg.connect(database_url, autocommit=True) as connection:
        for pdf_path in pdfs_by_row.values():
            original = find_stored_text(
                connection, pdf_path.name, pdfium.PARSER_NAME, pdfium.PARSER_VERSION
            )
            if original is None:
                typer.echo(f"{pdf_path.name} is not stored. Run: docintel data store")
                raise typer.Exit(code=1)
            pdf = pdf_path.read_bytes()
            copy = make_scanned_copy(pdf, hashlib.sha256(pdf).hexdigest())
            copy_path = SCANNED_FOLDER / scanned_file_name(pdf_path.name)
            copy_path.write_bytes(copy)
            parsed = store_contract(
                connection,
                s3_client,
                settings.s3_bucket,
                copy_path.name,
                copy,
                pdfium.PARSER_NAME,
                original.document_id,
            )
            if parsed is None:
                stored_before += 1
                continue
            pages += len(parsed.pages)
            for text in parsed.pages:
                if text.strip():
                    pages_with_text += 1

    typer.echo(f"Copies of the {contracts} contracts in {SCANNED_FOLDER}: {SETTINGS}.")
    typer.echo(
        f"Stored {len(pdfs_by_row) - stored_before} copies, {pages:,} pages. PDFium"
        f" reads text on {pages_with_text} of them. {stored_before} were stored"
        f" before. Their list is {contracts}{SCANNED}."
    )


@data_app.command("long")
def long_contracts(
    config_path: Path,
    contracts: str = typer.Option(help="The list whose contracts are looked at."),
    name: str = typer.Option(help="The new list's name, written to configs/."),
) -> None:
    """Write the list of a list's contracts that a configuration answers in parts."""
    settings = Settings()
    config, _ = read_run_config(config_path)
    pdfs_by_row = contract_pdfs(contracts)
    parser = text_parser(config.parser)
    version = installed_parser_version(parser)
    s3_client = make_s3_client(settings)
    long_rows = []
    parts = 0
    database_url = settings.database_url.get_secret_value()
    with psycopg.connect(database_url, autocommit=True) as connection:
        for row_name, pdf_path in pdfs_by_row.items():
            stored = find_stored_text(connection, pdf_path.name, parser, version)
            if stored is None:
                typer.echo(
                    f"{pdf_path.name} has no text from {version}. Run: docintel"
                    f" data store --parser {parser} --contracts {contracts}"
                )
                raise typer.Exit(code=1)
            contract_parts = count_parts(s3_client, settings.s3_bucket, config, stored)
            if contract_parts > 1:
                long_rows.append(row_name)
                parts += contract_parts

    text = "\n".join(long_rows) + "\n"
    # The file is committed, so line endings must not depend on the machine.
    (CONFIG_FOLDER / f"{name}.txt").write_text(text, encoding="utf-8", newline="\n")
    typer.echo(
        f"{len(long_rows)} of the {len(pdfs_by_row)} {contracts} contracts are"
        f" answered in parts by {config_path.stem}, {parts} parts in all."
        f" Their list is {name}."
    )


def installed_parser_version(parser: str) -> str:
    """Returns the version of a parser, or ends the command if it cannot be used."""
    try:
        return parser_version(parser)
    except ValueError as error:
        typer.echo(f"{error}.")
        raise typer.Exit(code=1) from error
    except PackageNotFoundError as error:
        typer.echo(f"{parser} is not installed. Run: uv sync --group {parser}")
        raise typer.Exit(code=1) from error


def phoenix_api_key(settings: Settings) -> str:
    """Returns the key for Phoenix, or ends the command if there is none."""
    key = ""
    if settings.phoenix_api_key is not None:
        key = settings.phoenix_api_key.get_secret_value()
    if not key:
        typer.echo(
            "DOCINTEL_PHOENIX_API_KEY is not set. Make a system key in Phoenix's"
            " settings and put it in .env."
        )
        raise typer.Exit(code=1)
    return key


@phoenix_app.command("prices")
def phoenix_prices() -> None:
    """Give Phoenix the price list, so it costs each answer as the report does."""
    settings = Settings()
    key = phoenix_api_key(settings)
    price_list = read_price_list(PRICES_PATH)
    try:
        done = write_prices(settings.phoenix_url, key, price_list)
    except (OSError, PhoenixError) as error:
        typer.echo(f"Phoenix at {settings.phoenix_url} took no prices: {error}")
        raise typer.Exit(code=1) from error
    for line in done:
        typer.echo(line)


@database_app.command("migrate")
def migrate() -> None:
    """Apply the numbered SQL files that the database has not run yet."""
    settings = Settings()
    applied = apply_migrations(
        settings.database_url.get_secret_value(), MIGRATIONS_FOLDER
    )
    if not applied:
        typer.echo("Nothing to apply: the database is up to date.")
    for file_name in applied:
        typer.echo(f"Applied {file_name}.")


@client_app.command("add")
def client_add(
    name: str,
    requests_per_minute: int = typer.Option(
        60, min=1, help="Requests the client may make in a minute."
    ),
    uploads_per_day: int = typer.Option(
        100, min=1, help="Contracts the client may upload in a day."
    ),
) -> None:
    """Add a client of the API, with its limits."""
    settings = Settings()
    database_url = settings.database_url.get_secret_value()
    with psycopg.connect(database_url, autocommit=True) as connection:
        try:
            add_client(connection, name, requests_per_minute, uploads_per_day)
        except psycopg.errors.UniqueViolation as error:
            typer.echo(f"A client named {name} exists already.")
            raise typer.Exit(code=1) from error
    typer.echo(
        f"Added {name}: {requests_per_minute} requests a minute,"
        f" {uploads_per_day} uploads a day. Make its key with: docintel key create"
        f" {name}"
    )


def client_id_or_exit(connection: psycopg.Connection, name: str) -> UUID:
    """Returns the id of the client with this name.

    Raises:
        typer.Exit: There is no such client.
    """
    client_id = read_client_id(connection, name)
    if client_id is None:
        typer.echo(f"No client is named {name}.")
        raise typer.Exit(code=1)
    return client_id


@key_app.command("create")
def key_create(client: str) -> None:
    """Make a key for a client, and print it once."""
    settings = Settings()
    database_url = settings.database_url.get_secret_value()
    with psycopg.connect(database_url, autocommit=True) as connection:
        key = create_key(connection, client_id_or_exit(connection, client))
    typer.echo(key)
    typer.echo("Keep it now: only its hash is stored, so it cannot be shown again.")


@key_app.command("revoke")
def key_revoke(key_id: str) -> None:
    """Revoke a key by its id, the part between the first two underscores."""
    settings = Settings()
    database_url = settings.database_url.get_secret_value()
    with psycopg.connect(database_url, autocommit=True) as connection:
        revoked = revoke_key(connection, key_id)
    if not revoked:
        typer.echo(f"No key in use has the id {key_id}.")
        raise typer.Exit(code=1)
    typer.echo(f"Revoked {key_id}.")


@key_app.command("list")
def key_list(client: str) -> None:
    """List a client's keys: their ids and dates, never the secret."""
    settings = Settings()
    database_url = settings.database_url.get_secret_value()
    with psycopg.connect(database_url, autocommit=True) as connection:
        keys = list_keys(connection, client_id_or_exit(connection, client))
    if not keys:
        typer.echo(f"{client} has no keys.")
    for key in keys:
        created = f"{key.created_at.astimezone(UTC):%Y-%m-%d %H:%M} UTC"
        if key.revoked_at is None:
            state = "in use"
        else:
            state = f"revoked {key.revoked_at.astimezone(UTC):%Y-%m-%d %H:%M} UTC"
        typer.echo(f"{key.id}  created {created}  {state}")


def committed_code() -> str:
    """Returns the commit the code is at, after checking nothing tracked has changed.

    Raises:
        typer.Exit: A tracked file differs from the commit, so the run could not
            be repeated from the commit alone.
    """
    changed = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=no"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    if changed:
        typer.echo("Commit or undo these changes first, so the run can be repeated:")
        typer.echo(changed)
        raise typer.Exit(code=1)
    return subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()


@app.command("run")
def run(
    config_path: Path,
    contracts: str = typer.Option(
        help="The list to run on, such as smoke, dev, e1, or e1-scanned for its copies."
    ),
    ceiling_usd: str = typer.Option(
        help="Limit in dollars per worker process for this run."
    ),
    trace_contract_text: bool = typer.Option(
        False, help="Send each contract's text and the model's answer with its trace."
    ),
) -> None:
    """Queue each contract of a list for the workers, and report the run if it ends."""
    settings = Settings()
    git_commit = committed_code()
    code_sha256 = hash_of_code(PACKAGE_FOLDER, PRICES_PATH)
    config, config_as_read = read_run_config(config_path)
    ceiling = Decimal(ceiling_usd)
    # Read here too, so that a model with no price fails before anything is queued.
    prices = read_prices(PRICES_PATH, config.model.model)
    pdfs_by_row = contract_pdfs(contracts)
    parser = text_parser(config.parser)
    version = installed_parser_version(parser)

    database_url = settings.database_url.get_secret_value()
    with psycopg.connect(database_url, autocommit=True) as connection:
        document_ids = []
        for pdf_path in pdfs_by_row.values():
            stored = find_stored_text(connection, pdf_path.name, parser, version)
            if stored is None:
                typer.echo(
                    f"{pdf_path.name} has no text from {version}. Run: docintel"
                    f" data store --parser {parser} --contracts {contracts}"
                )
                raise typer.Exit(code=1)
            document_ids.append(stored.document_id)
        # Together, so that no run is ever left without its jobs.
        with connection.transaction():
            run_id = add_run(
                connection,
                config_path.stem,
                config_as_read,
                version,
                git_commit,
                code_sha256,
                contracts,
                ceiling,
                trace_contract_text,
            )
            add_jobs(connection, run_id, document_ids)
        typer.echo(
            f"Run {run_id}: {len(document_ids)} {contracts} contracts queued, "
            f"ceiling ${ceiling} for each worker, prices read on {prices.read_on}."
        )
        if trace_contract_text:
            typer.echo("Its traces carry each contract's text and the model's answer.")
        else:
            typer.echo("Its traces carry no text from the contracts or the answers.")
        typer.echo(
            f"Workers built from this code ({code_sha256[:12]}) take them: "
            "docker compose up --detach --build worker, or docintel worker."
        )
        complete = follow_run(connection, run_id)
    if complete:
        typer.echo("")
        report(str(run_id))


@app.command("resume")
def resume(
    run_id: str,
    ceiling_usd: str = typer.Option(help="New limit in dollars per worker process."),
) -> None:
    """Carry on a run stopped by its ceiling with a higher one, and report it."""
    settings = Settings()
    database_url = settings.database_url.get_secret_value()
    with psycopg.connect(database_url, autocommit=True) as connection:
        resume_run(connection, UUID(run_id), Decimal(ceiling_usd))
        run = read_run(connection, UUID(run_id))
        if run is not None and run.open_service:
            typer.echo(
                f"Service run {run_id} goes on, ceiling per worker ${ceiling_usd}."
            )
            return
        complete = follow_run(connection, UUID(run_id))
    if complete:
        typer.echo("")
        report(run_id)


def follow_run(connection: psycopg.Connection, run_id: UUID) -> bool:
    """Prints each contract as its job ends, then how the run ended.

    Returns:
        Whether the run is complete. It returns as soon as the run is stopped.
    """
    printed = set()
    statuses = []
    while True:
        # Read before the jobs, so that every job ended by then is printed.
        run = read_run(connection, run_id)
        if run is None:
            typer.echo(f"There is no run {run_id}.")
            raise typer.Exit(code=1)
        for job_id, file_name, status in read_ended_jobs(connection, run_id):
            if job_id not in printed:
                printed.add(job_id)
                statuses.append(status)
                typer.echo(f"  {status:<13}{file_name}")
        if run.status != "running":
            break
        time.sleep(1)

    counts = Counter(statuses)
    typer.echo(f"Run {run.status}: {len(statuses)} contracts ended ({dict(counts)}).")
    if run.status == "stopped":
        typer.echo(f"{run.stop_reason}.")
        typer.echo(f"To carry it on: docintel resume {run_id} --ceiling-usd <more>")
    return run.status == "complete"


@service_app.command("open")
def service_open(
    config_path: Path,
    ceiling_usd: str = typer.Option(
        help="Limit in dollars per worker process for this run."
    ),
    trace_contract_text: bool = typer.Option(
        False, help="Send each contract's text and the model's answer with its trace."
    ),
) -> None:
    """Open the run that answers uploads, until it is closed."""
    settings = Settings()
    git_commit = committed_code()
    code_sha256 = hash_of_code(PACKAGE_FOLDER, PRICES_PATH)
    config, config_as_read = read_run_config(config_path)
    ceiling = Decimal(ceiling_usd)
    # Read here too, so that a model with no price fails before the run opens.
    read_prices(PRICES_PATH, config.model.model)
    version = installed_parser_version(text_parser(config.parser))

    database_url = settings.database_url.get_secret_value()
    with psycopg.connect(database_url, autocommit=True) as connection:
        try:
            run_id = add_run(
                connection,
                config_path.stem,
                config_as_read,
                version,
                git_commit,
                code_sha256,
                UPLOADS,
                ceiling,
                trace_contract_text,
                service=True,
            )
        except psycopg.errors.UniqueViolation as error:
            typer.echo("A service run is open already. Close it first.")
            raise typer.Exit(code=1) from error
    typer.echo(
        f"Service run {run_id} is open: uploads go into it, ceiling ${ceiling} for"
        f" each worker. Workers built from this code ({code_sha256[:12]}) take its"
        " jobs: docker compose up --detach --build worker scan-worker"
    )


@service_app.command("close")
def service_close() -> None:
    """Close the run that answers uploads; the uploads it holds are still answered."""
    settings = Settings()
    database_url = settings.database_url.get_secret_value()
    with psycopg.connect(database_url, autocommit=True) as connection:
        run_id = close_service_run(connection)
    if run_id is None:
        typer.echo("No service run is open.")
        raise typer.Exit(code=1)
    typer.echo(f"Closed service run {run_id}. It takes no more uploads.")


@app.command("api")
def api(
    host: str = typer.Option(
        "127.0.0.1", help="The address to listen on; 0.0.0.0 inside a container."
    ),
    port: int = typer.Option(8000, help="The port to listen on."),
) -> None:
    """Serve the HTTP API until stopped."""
    log_as_json()
    # No log configuration of uvicorn's own, so its lines are written as JSON too.
    uvicorn.run(make_app(Settings()), host=host, port=port, log_config=None)


@app.command("import")
def import_pdfs(
    folder: Path,
    api_address: str = typer.Option(
        "http://127.0.0.1:8000", "--api", help="The API's address."
    ),
) -> None:
    """Send a folder's PDFs, subfolders included, through the API.

    Files sent before queue nothing. The client's key is read from
    DOCINTEL_API_KEY.
    """
    # From the environment only: an option would leave the key in the shell's
    # history and in the list of running processes.
    key = os.environ.get("DOCINTEL_API_KEY")
    if not key:
        typer.echo("Set DOCINTEL_API_KEY to the client's key.")
        raise typer.Exit(code=1)
    headers = {"Authorization": f"Bearer {key}"}
    submissions = []
    # A 25 MB PDF on a slow connection takes a while to send.
    with httpx2.Client(base_url=api_address, headers=headers, timeout=120) as http:
        try:
            for submission in import_folder(http, folder):
                submissions.append(submission)
                about = submission.document_id or submission.reason
                typer.echo(f"{submission.outcome:<11}{submission.path}  {about}")
        except KeyRefusedError as error:
            typer.echo(f"The key was refused: {error} Nothing more was sent.")
            raise typer.Exit(code=1) from error
    totals = count_submissions(submissions)
    outcomes = ", ".join(f"{count} {name}" for name, count in totals.outcomes.items())
    typer.echo(f"Files sent: {totals.files} ({outcomes})")
    typer.echo(f"Documents they came to: {totals.documents}")
    typer.echo(f"Jobs queued: {totals.jobs_queued}")
    if totals.outcomes["unresolved"] > 0:
        typer.echo("Import the folder again to send the unresolved files.")


@app.command("worker")
def worker(
    scans: bool = typer.Option(
        False, help="Take only the uploads Docling reads. Needs Docling installed."
    ),
) -> None:
    """Take contracts from the job queue one at a time, until stopped."""
    settings = Settings()
    provider = make_tracer_provider(settings.phoenix_url, phoenix_api_key(settings))
    trace.set_tracer_provider(provider)
    log_as_json()
    logger = logging.getLogger(__name__)
    s3_client = make_s3_client(settings)
    code_sha256 = hash_of_code(PACKAGE_FOLDER, PRICES_PATH)
    stop = threading.Event()
    # Ctrl+C, or `docker stop`: the worker finishes the contract it holds first.
    signal.signal(signal.SIGINT, lambda number, frame: stop.set())
    signal.signal(signal.SIGTERM, lambda number, frame: stop.set())

    database_url = settings.database_url.get_secret_value()
    try:
        with (
            psycopg.connect(database_url, autocommit=True) as connection,
            psycopg.connect(database_url, autocommit=True) as heartbeat_connection,
        ):
            logger.info("Waiting for jobs of runs made from code %s.", code_sha256[:12])
            run_worker(
                connection,
                heartbeat_connection,
                s3_client,
                settings.s3_bucket,
                lambda base_url: make_sdk(settings, base_url),
                code_sha256,
                stop,
                scans,
            )
    finally:
        # Sends the spans still waiting, also those of a worker that crashed.
        provider.shutdown()
    logger.info("Stopped.")


class RunNotReportableError(Exception):
    """The run does not exist, or did not finish, so it has no result to report."""


def report_run(
    connection: psycopg.Connection,
    run_id: UUID,
    gold_by_file_name: dict[str, dict[str, GoldAnswer]],
    reports_folder: Path,
) -> Path:
    """Scores a finished run, exports its results, and writes its report from them.

    Args:
        connection: The database the run is in.
        run_id: The run.
        gold_by_file_name: CUAD's answers in scoring form, by the PDF's file name.
        reports_folder: Where the run's folder of result files and report goes.

    Returns:
        The folder written.

    Raises:
        RunNotReportableError: There is no such run, or it is not complete.
    """
    run = read_run(connection, run_id)
    if run is None:
        raise RunNotReportableError(f"there is no run {run_id}")
    # A stopped or unfinished run lacks contracts, so its scores would mislead.
    if run.status != "complete":
        raise RunNotReportableError(f"run {run_id} is {run.status}, not complete")

    fields = {field.name: field for field in ALL_FIELDS}
    extractions = read_extractions(connection, run_id)
    gold_values = []
    for extraction in extractions:
        for gold_row in gold_rows(gold_by_file_name[extraction.file_name]):
            gold_values.append((extraction.document_id, *gold_row))
    document_ids = [extraction.document_id for extraction in extractions]
    score_values = []
    contracts = []
    # All of a run's scores are replaced together, or none are.
    with connection.transaction():
        replace_gold_values(connection, gold_values)
        # Scored from what the database holds, as any later run will be.
        stored_gold = read_gold_values(connection, document_ids)
        for extraction in extractions:
            gold_by_field = {}
            for field_name, kind, rule, values in stored_gold[extraction.document_id]:
                gold_by_field[field_name] = read_gold_row(
                    fields[field_name], kind, rule, values
                )
            # A contract answered in parts is scored on its parts' first answers
            # merged, as its final record is merged from the answers kept.
            records = {
                "first": merge_stored_records(extraction.first_records),
                "final": extraction.record,
            }
            for output, record in records.items():
                for score_row in score_rows(gold_by_field, answers_of_record(record)):
                    score_values.append((extraction.extraction_id, output, *score_row))
            reason = None
            if extraction.record is None:
                reason = extraction.reason
            contracts.append(
                ContractResult(
                    contract=extraction.file_name,
                    status=extraction.status,
                    answered=extraction.record is not None,
                    reason=reason,
                    parts=extraction.parts,
                    from_cache=extraction.from_cache,
                    input_tokens=extraction.input_tokens,
                    cached_input_tokens=extraction.cached_input_tokens,
                    output_tokens=extraction.output_tokens,
                    cost_usd=extraction.cost_usd,
                    parse_seconds=extraction.parse_seconds,
                    total_seconds=extraction.total_seconds,
                )
            )
        replace_scores(connection, run_id, score_values)

    folder = reports_folder / f"{run.config_name}-{run.contract_list}-{run_id}"
    export_run(
        folder,
        read_scores(connection, run_id, "final"),
        read_scores(connection, run_id, "first"),
        contracts,
        read_outputs(connection, run_id),
        read_problems(connection, run_id),
    )
    report = compute_report(folder)
    intervals = intervals_from_files(folder)
    validation = validation_lines(compute_validation(folder))
    model = run.config["model"]["name"]
    about = [
        f"Run `{run_id}` of configuration `{run.config_name}` on the"
        f" `{run.contract_list}` list, at commit `{run.git_commit}`.",
        f"Model `{model}`, prompt version {run.config['prompt_version']},"
        f" parser `{run.config['parser']}`.",
        f"Started {run.started_at.astimezone(UTC):%Y-%m-%d %H:%M} UTC,"
        f" ceiling per worker ${run.cost_ceiling_usd:.2f}.",
    ]
    title = f"{run.config_name} on {run.contract_list}"
    write_report(folder, title, about, report, intervals, validation)
    return folder


@app.command("summary")
def summary(run_id: str) -> None:
    """Recompute the headline numbers from a saved run, offline."""
    try:
        result = compute_report(report_folder(run_id))
    except (ValueError, duckdb.Error) as error:
        typer.echo(f"Cannot summarize run: {error}", err=True)
        raise typer.Exit(code=1) from error
    typer.echo("\n".join(summary_lines(result)).replace("**", ""))


@app.command("report")
def report(run_id: str) -> None:
    """Score a finished run against CUAD and write its report into reports/."""
    settings = Settings()
    gold_answers = read_gold_answers(load_cuad_answers(MASTER_CLAUSES_PATH))
    pdfs_by_row = find_contract_pdfs(PDF_FOLDER, list(gold_answers))
    gold_by_file_name = {}
    for row_name, pdf_path in pdfs_by_row.items():
        gold_by_file_name[pdf_path.name] = gold_answers[row_name]
    database_url = settings.database_url.get_secret_value()
    with psycopg.connect(database_url, autocommit=True) as connection:
        try:
            folder = report_run(
                connection, UUID(run_id), gold_by_file_name, REPORTS_FOLDER
            )
        except RunNotReportableError as error:
            typer.echo(f"No report: {error}.")
            raise typer.Exit(code=1) from error
    typer.echo((folder / "report.md").read_text(encoding="utf-8"))
    typer.echo(f"Written to {folder}.")


@app.command("compare")
def compare(
    run_ids: list[str],
    name: str = typer.Option(help="The comparison's name, and its folder in reports/."),
) -> None:
    """Compare reported runs on the same contracts, and name the best for its cost."""
    folder = REPORTS_FOLDER / name
    try:
        results = [read_run_result(report_folder(run_id)) for run_id in run_ids]
        verdict = decide(results)
        write_comparison(folder, name, results, verdict)
    except (ValueError, duckdb.Error) as error:
        typer.echo(f"No comparison: {error}.")
        raise typer.Exit(code=1) from error
    typer.echo((folder / "comparison.md").read_text(encoding="utf-8"))
    typer.echo(f"Written to {folder}.")


@app.command("cascade")
def cascade(
    cheap_run_id: str,
    strong_run_ids: list[str],
    name: str = typer.Option(help="The comparison's name, and its folder in reports/."),
) -> None:
    """Work out what sending only the contracts that need review on would give."""
    cascades = []
    for strong_run_id in strong_run_ids:
        try:
            cascades.append(
                combine(report_folder(cheap_run_id), report_folder(strong_run_id))
            )
        except ValueError as error:
            typer.echo(f"No cascade: {error}.")
            raise typer.Exit(code=1) from error
    folder = REPORTS_FOLDER / name
    write_cascades(folder, f"{name}: cascades", cascades)
    typer.echo((folder / "cascade.md").read_text(encoding="utf-8"))
    typer.echo(f"Written to {folder}.")


@app.command("shortlist")
def shortlist(
    run_ids: list[str],
    name: str = typer.Option(help="The result's name, and its folder in reports/."),
) -> None:
    """List the contracts with any of three risky clauses, checked against CUAD."""
    folder = REPORTS_FOLDER / name
    try:
        results = [make_shortlist(report_folder(run_id)) for run_id in run_ids]
    except duckdb.Error as error:
        typer.echo(f"No shortlist: {error}.")
        raise typer.Exit(code=1) from error
    title = f"{name}: uncapped liability, change of control or non-compete"
    write_shortlist(folder, title, results)
    typer.echo((folder / "shortlist.md").read_text(encoding="utf-8"))
    typer.echo(f"Written to {folder}.")


@app.command("agreement")
def agreement(
    whole_run_id: str,
    split_run_id: str,
    name: str = typer.Option(help="The comparison's name, and its folder in reports/."),
) -> None:
    """Compare the records a run merged from parts with another run's whole records."""
    whole_name = report_folder(whole_run_id).name
    split_name = report_folder(split_run_id).name
    settings = Settings()
    database_url = settings.database_url.get_secret_value()
    with psycopg.connect(database_url, autocommit=True) as connection:
        whole_by_contract = {}
        for extraction in read_extractions(connection, UUID(whole_run_id)):
            whole_by_contract[extraction.file_name] = extraction
        split_extractions = read_extractions(connection, UUID(split_run_id))
        problems = read_problems(connection, UUID(split_run_id))

    pairs = []
    whole_compared = []
    split_compared = []
    for extraction in split_extractions:
        whole = whole_by_contract.get(extraction.file_name)
        # A contract either run has no record of has nothing to compare.
        if whole is None or whole.record is None or extraction.record is None:
            continue
        pairs.append((whole.record, extraction.record))
        whole_compared.append(whole)
        split_compared.append(extraction)
    if not pairs:
        typer.echo("No contract has a record in both runs.")
        raise typer.Exit(code=1)

    compared_names = {extraction.file_name for extraction in split_compared}
    warnings: Counter[str] = Counter()
    for contract, _, _, rule, field_name, _ in problems:
        if rule == "parts_disagree" and contract in compared_names:
            warnings[str(field_name)] += 1
    totals = [
        run_totals(whole_name, whole_compared),
        run_totals(split_name, split_compared),
    ]
    folder = REPORTS_FOLDER / name
    write_agreement(
        folder,
        f"{name}: merged records against whole ones",
        compare_records(pairs),
        warnings,
        totals,
    )
    typer.echo((folder / "agreement.md").read_text(encoding="utf-8"))
    typer.echo(f"Written to {folder}.")


def run_totals(name: str, extractions: list[ExtractionRow]) -> RunTotals:
    """Adds up the requests, tokens and cost of a run's contracts."""
    parts = 0
    input_tokens = 0
    output_tokens = 0
    cost_usd = Decimal(0)
    for extraction in extractions:
        # Only a failed contract has no count of parts, and it has no record.
        assert extraction.parts is not None
        parts += extraction.parts
        input_tokens += extraction.input_tokens
        output_tokens += extraction.output_tokens
        cost_usd += extraction.cost_usd
    return RunTotals(
        name=name,
        contracts=len(extractions),
        parts=parts,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cost_usd=cost_usd,
    )


def report_folder(run_id: str) -> Path:
    """Finds a reported run's folder of result files, or stops with what to run."""
    folders = list(REPORTS_FOLDER.glob(f"*-{run_id}"))
    if len(folders) != 1:
        typer.echo(f"Run {run_id} has no report. Run: docintel report {run_id}")
        raise typer.Exit(code=1)
    return folders[0]
