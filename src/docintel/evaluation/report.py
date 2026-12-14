"""A run's results as Parquet files, and its report computed from them in DuckDB."""

import csv
import tempfile
from collections import Counter
from dataclasses import astuple, dataclass
from decimal import Decimal
from pathlib import Path

import duckdb

from docintel.domain.fields import ALL_FIELDS, FieldType
from docintel.evaluation.intervals import (
    DRAWS,
    RESAMPLING_SEED,
    Interval,
    IntervalReport,
    ScoreIntervals,
    report_intervals,
)
from docintel.evaluation.metrics import (
    LOW_SUPPORT_LIMIT,
    Scores,
    add_counts,
    add_up_by_field,
    counts_by_type,
    mean_scores,
    scores_from_counts,
    support,
)
from docintel.evaluation.scoring import Counts, CountsByContract

# The scores of the answers the contracts ended with, and of the model's first ones.
SCORES_FILE = "scores.parquet"
FIRST_SCORES_FILE = "first_scores.parquet"
CONTRACTS_FILE = "contracts.parquet"
TIMED_ANSWERS = "FILTER (WHERE answered AND NOT from_cache)"
OUTPUTS_FILE = "outputs.parquet"
PROBLEMS_FILE = "problems.parquet"

# The rows of the result files.
# A contract, one of its fields, the three counts, and the skip rule or None.
type ScoreRow = tuple[str, str, int, int, int, str | None]
# A contract, first or repair, whether it passed the checks and came from the cache,
# the tokens in, those of them cached, the tokens out, the cost and the seconds.
type OutputRow = tuple[str, str, bool, bool, int, int, int, Decimal, float]
# A contract, first, repair or merged, the layer, the rule, the field and the severity.
type ProblemRow = tuple[str, str, str, str, str | None, str]


@dataclass(frozen=True)
class ContractResult:
    """How one contract of a run ended, and what it took."""

    contract: str
    status: str
    answered: bool
    # Why there is no record, or None when there is one.
    reason: str | None
    # How many parts it was answered in: 1 when sent whole, None when it failed.
    parts: int | None
    from_cache: bool
    input_tokens: int
    cached_input_tokens: int
    output_tokens: int
    cost_usd: Decimal
    # The parser's time, spent once when the text was stored.
    parse_seconds: float
    total_seconds: float


@dataclass(frozen=True)
class Line:
    """One line of the report: what it is for, its counts and its scores."""

    name: str
    counts: Counts

    @property
    def scores(self) -> Scores:
        """Use the same formula as the resampling and validation reports."""
        return scores_from_counts(self.counts)


@dataclass(frozen=True)
class RunReport:
    """Scores and operational measurements for one run."""

    by_field: list[Line]
    by_field_type: list[Line]
    micro: Line
    macro: Scores
    skips: list[tuple[str, str, int]]
    attempted: int
    answered: int
    statuses: dict[str, int]
    unanswered: list[tuple[str, str, str]]
    cost_usd: Decimal
    disagreements: int
    cached: int
    seconds_median: float | None
    seconds_95th: float | None
    # Early exports did not record parser time or individual model calls.
    parse_seconds: float | None
    spent_usd: Decimal | None

    @property
    def passed(self) -> int:
        """Contracts that passed immediately or after a repair."""
        return self.statuses.get("valid", 0) + self.statuses.get("repaired", 0)


def export_run(
    folder: Path,
    scores: list[ScoreRow],
    first_scores: list[ScoreRow],
    contracts: list[ContractResult],
    outputs: list[OutputRow],
    problems: list[ProblemRow],
) -> None:
    """Writes everything the report is computed from as Parquet files in the folder.

    Args:
        folder: Where the files go, next to the report made from them.
        scores: The counts of each field of each contract, on its final answer.
        first_scores: The same, on the first answer of the model.
        contracts: How each contract of the run ended.
        outputs: The model's answers, first and repair.
        problems: What the checks found in those answers.
    """
    folder.mkdir(parents=True, exist_ok=True)
    contract_rows = [astuple(result) for result in contracts]
    # DuckDB inserts Python rows one at a time; a CSV file it reads in one pass.
    with tempfile.TemporaryDirectory() as temporary, duckdb.connect() as database:
        tables = (
            (SCORES_FILE, SCORES_COLUMNS, with_field_columns(scores)),
            (FIRST_SCORES_FILE, SCORES_COLUMNS, with_field_columns(first_scores)),
            (CONTRACTS_FILE, CONTRACTS_COLUMNS, contract_rows),
            (OUTPUTS_FILE, OUTPUTS_COLUMNS, outputs),
            (PROBLEMS_FILE, PROBLEMS_COLUMNS, problems),
        )
        for file_name, columns, rows in tables:
            csv_path = Path(temporary) / "rows.csv"
            with csv_path.open("w", encoding="utf-8", newline="") as file:
                csv.writer(file, lineterminator="\n").writerows(rows)
            # COPY takes no parameters; both paths are ours, so they are quoted here.
            source = csv_path.as_posix().replace("'", "''")
            target = (folder / file_name).as_posix().replace("'", "''")
            # The format is stated, as it cannot be guessed from a file with no rows,
            # nor from one with line breaks in its values.
            database.execute(
                f"COPY (SELECT * FROM read_csv('{source}', auto_detect = false,"
                " header = false, delim = ',', quote = '\"', escape = '\"',"
                f" columns = {columns}, nullstr = '')) TO '{target}' (FORMAT parquet)"
            )


def with_field_columns(scores: list[ScoreRow]) -> list[tuple[object, ...]]:
    """Adds the position and the type of its field to each row, for the report's SQL."""
    positions = {field.name: i for i, field in enumerate(ALL_FIELDS)}
    rows: list[tuple[object, ...]] = []
    for contract, field_name, *counts_and_rule in scores:
        position = positions[field_name]
        field_type = ALL_FIELDS[position].type.value
        rows.append((contract, position, field_name, field_type, *counts_and_rule))
    return rows


SCORES_COLUMNS = {
    "contract": "VARCHAR",
    "field_position": "INTEGER",
    "field_name": "VARCHAR",
    "field_type": "VARCHAR",
    "true_positives": "INTEGER",
    "false_positives": "INTEGER",
    "false_negatives": "INTEGER",
    "skip_rule": "VARCHAR",
}

CONTRACTS_COLUMNS = {
    "contract": "VARCHAR",
    "status": "VARCHAR",
    "answered": "BOOLEAN",
    "reason": "VARCHAR",
    "parts": "INTEGER",
    "from_cache": "BOOLEAN",
    "input_tokens": "INTEGER",
    "cached_input_tokens": "INTEGER",
    "output_tokens": "INTEGER",
    "cost_usd": "DECIMAL(12, 6)",
    "parse_seconds": "DOUBLE",
    "total_seconds": "DOUBLE",
}

OUTPUTS_COLUMNS = {
    "contract": "VARCHAR",
    "kind": "VARCHAR",
    "passed": "BOOLEAN",
    "from_cache": "BOOLEAN",
    "input_tokens": "INTEGER",
    "cached_input_tokens": "INTEGER",
    "output_tokens": "INTEGER",
    "cost_usd": "DECIMAL(12, 6)",
    "seconds": "DOUBLE",
}

PROBLEMS_COLUMNS = {
    "contract": "VARCHAR",
    "output_kind": "VARCHAR",
    "layer": "VARCHAR",
    "rule": "VARCHAR",
    "field_name": "VARCHAR",
    "severity": "VARCHAR",
}


def compute_report(folder: Path) -> RunReport:
    """Read the saved counts and measure what happened to each contract."""
    counts = counts_from_file(folder / SCORES_FILE)
    fields = add_up_by_field(list(counts.values()))
    by_field = [Line(name, values) for name, values in fields.items()]
    by_type = [
        Line(kind.value, values) for kind, values in counts_by_type(fields).items()
    ]

    with duckdb.connect() as db:
        contracts = db.read_parquet(str(folder / CONTRACTS_FILE))
        statuses = contracts.select("contract, status").fetchall()
        if (
            not statuses
            or len(statuses) != len(counts)
            or {name for name, _ in statuses} != counts.keys()
        ):
            raise ValueError("Expected one result and one set of scores per contract")
        disagreements = sum(
            any(c.false_positives or c.false_negatives for c in counts[name].values())
            for name, status in statuses
            if status in ("valid", "repaired")
        )
        parse_time = (
            "sum(parse_seconds)" if "parse_seconds" in contracts.columns else "NULL"
        )
        answered, cost, cached, median, p95, parse_seconds = contracts.aggregate(
            "countif(answered), sum(cost_usd), countif(from_cache),"
            f" median(total_seconds) {TIMED_ANSWERS},"
            f" quantile_cont(total_seconds, 0.95) {TIMED_ANSWERS},"
            f" {parse_time}"
        ).fetchall()[0]
        unanswered = (
            contracts.filter("NOT answered")
            .select("contract, status, reason")
            .order("contract")
            .fetchall()
        )
        skips = db.execute(
            "SELECT field_name, skip_rule, count(*) FROM read_parquet(?)"
            " WHERE skip_rule IS NOT NULL"
            " GROUP BY field_position, field_name, skip_rule"
            " ORDER BY field_position, skip_rule",
            [str(folder / SCORES_FILE)],
        ).fetchall()
        spent = None
        if (folder / OUTPUTS_FILE).exists():
            outputs = db.read_parquet(str(folder / OUTPUTS_FILE))
            spent = (
                outputs.filter("NOT from_cache")
                .aggregate("coalesce(sum(cost_usd), 0)")
                .fetchall()[0][0]
            )

    return RunReport(
        by_field=by_field,
        by_field_type=by_type,
        micro=Line("micro", add_counts(list(fields.values()))),
        macro=mean_scores([line.scores for line in by_field]),
        skips=[(name, rule, n) for name, rule, n in skips],
        attempted=len(statuses),
        answered=answered,
        statuses=dict(sorted(Counter(status for _, status in statuses).items())),
        unanswered=[(name, status, reason) for name, status, reason in unanswered],
        cost_usd=cost,
        disagreements=disagreements,
        cached=cached,
        seconds_median=median,
        seconds_95th=p95,
        parse_seconds=parse_seconds,
        spent_usd=spent,
    )


def intervals_from_files(folder: Path) -> IntervalReport:
    """Finds the 95% intervals by drawing the exported contracts again.

    Done in Python with the same code as every other interval, because drawing
    1,000 samples of contracts is awkward to say in SQL.
    """
    counts_by_contract = counts_from_file(folder / SCORES_FILE)
    return report_intervals(counts_by_contract, RESAMPLING_SEED, DRAWS)


def counts_from_file(path: Path) -> CountsByContract:
    """Reads the counts back from a file of scores."""
    with duckdb.connect() as db:
        rows = (
            db.read_parquet(str(path))
            .select(
                "contract, field_name, true_positives, false_positives,"
                " false_negatives, skip_rule"
            )
            .fetchall()
        )
    expected = {field.name for field in ALL_FIELDS}
    seen: dict[str, set[str]] = {}
    counts: CountsByContract = {}
    for contract, name, tp, fp, fn, skip in rows:
        fields = seen.setdefault(contract, set())
        if name in fields or name not in expected:
            raise ValueError(f"Invalid or duplicate field {name} for {contract}")
        if None in (tp, fp, fn) or min(tp, fp, fn) < 0:
            raise ValueError(f"Invalid counts for field {name} of {contract}")
        if skip is not None and any((tp, fp, fn)):
            raise ValueError(f"Skipped field {name} has counts for {contract}")
        fields.add(name)
        record = counts.setdefault(contract, {})
        if skip is None:
            record[name] = Counts(tp, fp, fn)
    for contract, fields in seen.items():
        if fields != expected:
            raise ValueError(
                f"Missing fields for {contract}: {sorted(expected - fields)}"
            )
    return counts


def percent(value: float | None) -> str:
    """Writes a score as a percentage with one decimal, or a dash without one."""
    if value is None:
        return "-"
    return f"{value * 100:.1f}"


def cost_per_thousand(cost_usd: Decimal, contracts: int) -> Decimal:
    """Gives what 1,000 contracts would cost at the run's cost per contract."""
    if contracts == 0:
        return Decimal(0)
    return cost_usd / contracts * 1000


def with_interval(value: float | None, interval: Interval | None) -> str:
    """Writes a score and its 95% interval, such as 81.2 (78.0 to 84.3)."""
    if interval is None:
        return percent(value)
    return f"{percent(value)} ({percent(interval.low)} to {percent(interval.high)})"


def score_cells(scores: Scores, intervals: ScoreIntervals) -> list[str]:
    """The precision, recall and F1 cells of one line."""
    return [
        with_interval(scores.precision, intervals.precision),
        with_interval(scores.recall, intervals.recall),
        with_interval(scores.f1, intervals.f1),
    ]


def table(header: list[str], rows: list[list[str]]) -> list[str]:
    """Writes a Markdown table."""
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    return lines


def seconds(value: float | None) -> str:
    """Show a dash when no uncached record was timed."""
    return "-" if value is None else f"{value:.1f}"


def summary_lines(report: RunReport) -> list[str]:
    """Summarize the saved results without a database or a model call."""
    scores = report.micro.scores
    counts = report.micro.counts
    per_thousand = cost_per_thousand(report.cost_usd, report.attempted)
    skipped = sum(n for _, _, n in report.skips)
    return [
        f"Contracts answered: **{report.answered} of {report.attempted}**.",
        f"Micro F1 {percent(scores.f1)}, precision {percent(scores.precision)},"
        f" recall {percent(scores.recall)},"
        f" macro F1 {percent(report.macro.f1)} (percent).",
        f"Matched {counts.true_positives}, extra {counts.false_positives},"
        f" missed {counts.false_negatives}. Skipped field cases: {skipped}.",
        f"Passed automated checks: {report.passed}. Of those, {report.disagreements}"
        " differed from CUAD on at least one scored answer.",
        f"Model cost at list price: ${report.cost_usd:.4f},"
        f" ${per_thousand:.2f} per 1,000 contracts.",
        f"Fully cached: {report.cached}. Seconds per record with new calls:"
        f" median {seconds(report.seconds_median)},"
        f" 95th percentile {seconds(report.seconds_95th)}.",
    ]


def write_report(
    folder: Path,
    title: str,
    about: list[str],
    report: RunReport,
    intervals: IntervalReport,
    validation: list[str],
) -> None:
    """Writes report.md and report.csv into the folder of the result files.

    Args:
        folder: The folder of the result files.
        title: The title of the report.
        about: What the run was, one sentence in each.
        report: What was computed from the result files.
        intervals: The intervals of its scores.
        validation: The lines of the section on validation.
    """
    lines = [f"# {title}", ""]
    for sentence in about:
        lines.append(f"- {sentence}")
    lines += [f"- {line}" for line in summary_lines(report)]
    if report.spent_usd is not None:
        lines.append(f"- New model calls at list price: ${report.spent_usd:.4f}.")
    lines += [
        "",
        "Missing records count as empty answers. Scores are percentages"
        " with 95% intervals.",
        "",
    ]

    lines += ["## Overall", ""]
    lines += table(
        ["", "Precision", "Recall", "F1"],
        [
            ["Micro (counts of all fields added)"]
            + score_cells(report.micro.scores, intervals.micro),
            ["Macro (mean of the 41 fields)"]
            + score_cells(report.macro, intervals.macro),
        ],
    )

    lines += ["", "## By field type", ""]
    rows = []
    for line in report.by_field_type:
        field_type = FieldType(line.name)
        rows.append(
            [line.name, str(support(line.counts))]
            + score_cells(line.scores, intervals.by_field_type[field_type])
        )
    lines += table(["Field type", "Support", "Precision", "Recall", "F1"], rows)

    lines += ["", "## By field", ""]
    lines.append(
        f"Support is the number of CUAD answers: contracts, or party names. Under"
        f" {LOW_SUPPORT_LIMIT} it is marked low, and the score is not to be read alone."
    )
    lines.append("")
    rows = []
    for line in report.by_field:
        label = str(support(line.counts))
        if support(line.counts) < LOW_SUPPORT_LIMIT:
            label += " (low)"
        rows.append(
            [
                f"`{line.name}`",
                label,
                str(line.counts.true_positives),
                str(line.counts.false_positives),
                str(line.counts.false_negatives),
            ]
            + score_cells(line.scores, intervals.by_field[line.name])
        )
    lines += table(
        ["Field", "Support", "TP", "FP", "FN", "Precision", "Recall", "F1"], rows
    )

    lines += ["", "## Cases skipped, by rule", ""]
    if report.skips:
        skip_rows = []
        for field_name, rule, count in report.skips:
            skip_rows.append([f"`{field_name}`", rule, str(count)])
        lines += table(["Field", "Rule", "Contracts"], skip_rows)
    else:
        lines.append("None.")

    lines += ["", "## Contracts without a record", ""]
    if report.unanswered:
        unanswered_rows = []
        for contract, status, reason in report.unanswered:
            unanswered_rows.append([contract, status, reason or "-"])
        lines += table(["Contract", "Status", "Why"], unanswered_rows)
    else:
        lines.append("None.")
    lines += ["", *validation]
    (folder / "report.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8", newline="\n"
    )

    write_csv(folder, report, intervals)


def write_csv(folder: Path, report: RunReport, intervals: IntervalReport) -> None:
    """Writes every line of the report with its counts, scores and intervals."""
    header = [
        "level",
        "name",
        "support",
        "true_positives",
        "false_positives",
        "false_negatives",
        "low_support",
    ]
    for score_name in ("precision", "recall", "f1"):
        header += [score_name, f"{score_name}_low", f"{score_name}_high"]
    rows = []
    for line in report.by_field:
        rows.append(csv_row("field", line, intervals.by_field[line.name]))
    for line in report.by_field_type:
        rows.append(
            csv_row("field_type", line, intervals.by_field_type[FieldType(line.name)])
        )
    rows.append(csv_row("overall", report.micro, intervals.micro))
    rows.append(
        [
            "overall",
            "macro",
            "",
            "",
            "",
            "",
            "",
            *score_values(report.macro, intervals.macro),
        ]
    )
    with (folder / "report.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def csv_row(level: str, line: Line, intervals: ScoreIntervals) -> list[object]:
    """One CSV row; the macro line has no counts of its own, so they are empty."""
    return [
        level,
        line.name,
        support(line.counts),
        *astuple(line.counts),
        support(line.counts) < LOW_SUPPORT_LIMIT,
        *score_values(line.scores, intervals),
    ]


def score_values(scores: Scores, intervals: ScoreIntervals) -> list[object]:
    """The three scores and their intervals at CSV precision."""
    row: list[object] = []
    pairs = (
        (scores.precision, intervals.precision),
        (scores.recall, intervals.recall),
        (scores.f1, intervals.f1),
    )
    for value, interval in pairs:
        row.append("" if value is None else round(value, 6))
        if interval is None:
            row += ["", ""]
        else:
            row += [round(interval.low, 6), round(interval.high, 6)]
    return row
