"""What the checks found in a run and what the repairs changed: a report section."""

from collections import Counter
from dataclasses import dataclass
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
    difference_intervals,
    report_intervals,
    subtract_reports,
)
from docintel.evaluation.metrics import Report, Scores, add_up_by_field, score_report
from docintel.evaluation.report import (
    CONTRACTS_FILE,
    FIRST_SCORES_FILE,
    OUTPUTS_FILE,
    PROBLEMS_FILE,
    SCORES_FILE,
    cost_per_thousand,
    counts_from_file,
    percent,
    score_cells,
    table,
)
from docintel.evaluation.scoring import CountsByContract

# An interval drawn from fewer records than this says little about them.
FEWEST_TO_COMPARE = 10


@dataclass(frozen=True)
class Comparison:
    """The scores of some contracts on their first answers and on their final ones."""

    first: Report
    final: Report
    # Final minus first, and the interval of that over the same draws for both.
    change: Report
    change_intervals: IntervalReport


@dataclass(frozen=True)
class Group:
    """The scores of some contracts on their final answers."""

    contracts: int
    scores: Scores
    intervals: ScoreIntervals


@dataclass(frozen=True)
class Repairs:
    """What the repairs of a run took, at list price."""

    # Those answered, and those of them answered by a call and not from the cache.
    answers: int
    calls: int
    input_tokens: int
    cached_input_tokens: int
    output_tokens: int
    cost_usd: Decimal
    seconds_per_call: float | None


@dataclass(frozen=True)
class ValidationReport:
    """Everything the section says, computed from the result files."""

    # Layer, rule, severity, how many problems, and in how many contracts.
    problems: list[tuple[str, str, str, int, int]]
    # How many contracts ended with each status.
    statuses: Counter[str]
    # The contracts answered in parts, their parts in all, and the most in one.
    split_contracts: int
    split_parts: int
    most_parts: int
    every_contract: Comparison
    # Only the contracts that had a repair, or None when none had.
    repaired_contracts: Comparison | None
    needs_review: Group | None
    # The valid and the repaired, which need no reviewer.
    others: Group | None
    repairs: Repairs


def compute_validation(folder: Path) -> ValidationReport:
    """Computes the section from the result files of a run."""
    first = counts_from_file(folder / FIRST_SCORES_FILE)
    final = counts_from_file(folder / SCORES_FILE)
    contracts_file = {"contracts": (folder / CONTRACTS_FILE).as_posix()}
    outputs_file = {"outputs": (folder / OUTPUTS_FILE).as_posix()}
    problems_file = {"problems": (folder / PROBLEMS_FILE).as_posix()}
    with duckdb.connect() as database:
        statuses = database.execute(
            "SELECT contract, status FROM read_parquet($contracts)", contracts_file
        ).fetchall()
        split = database.execute(
            "SELECT count(*), coalesce(sum(parts), 0), coalesce(max(parts), 0)"
            " FROM read_parquet($contracts) WHERE parts > 1",
            contracts_file,
        ).fetchone()
        repaired = database.execute(
            "SELECT contract FROM read_parquet($outputs) WHERE kind = 'repair'",
            outputs_file,
        ).fetchall()
        problems = database.execute(
            "SELECT layer, rule, severity, count(*), count(DISTINCT contract)"
            " FROM read_parquet($problems) WHERE output_kind = 'first'"
            " GROUP BY layer, rule, severity ORDER BY severity, layer, rule",
            problems_file,
        ).fetchall()
        repairs = database.execute(
            "SELECT count(*), count(*) FILTER (WHERE NOT from_cache),"
            " coalesce(sum(input_tokens), 0), coalesce(sum(cached_input_tokens), 0),"
            " coalesce(sum(output_tokens), 0), coalesce(sum(cost_usd), 0),"
            " avg(seconds) FILTER (WHERE NOT from_cache)"
            " FROM read_parquet($outputs) WHERE kind = 'repair'",
            outputs_file,
        ).fetchone()
    # An aggregate without GROUP BY always gives one row.
    assert repairs is not None and split is not None

    with_repair = [contract for (contract,) in repaired]
    needs_review = []
    others = []
    for contract, status in statuses:
        if status == "needs_review":
            needs_review.append(contract)
        elif status in ("valid", "repaired"):
            others.append(contract)
    repaired_contracts = None
    if with_repair:
        repaired_contracts = compare(only(first, with_repair), only(final, with_repair))
    return ValidationReport(
        problems=[(row[0], row[1], row[2], row[3], row[4]) for row in problems],
        statuses=Counter(status for _, status in statuses),
        split_contracts=split[0],
        split_parts=split[1],
        most_parts=split[2],
        every_contract=compare(first, final),
        repaired_contracts=repaired_contracts,
        needs_review=score_group(only(final, needs_review)),
        others=score_group(only(final, others)),
        repairs=Repairs(*repairs),
    )


def only(counts: CountsByContract, contracts: list[str]) -> CountsByContract:
    """Keeps the counts of these contracts."""
    return {contract: counts[contract] for contract in contracts}


def compare(first: CountsByContract, final: CountsByContract) -> Comparison:
    """Scores the same contracts on their first answers and on their final ones."""
    first_report = score(first)
    final_report = score(final)
    return Comparison(
        first=first_report,
        final=final_report,
        change=subtract_reports(final_report, first_report),
        change_intervals=difference_intervals(final, first, RESAMPLING_SEED, DRAWS),
    )


def score(counts: CountsByContract) -> Report:
    """Scores the contracts together."""
    return score_report(add_up_by_field(list(counts.values())))


def score_group(counts: CountsByContract) -> Group | None:
    """Scores some of the contracts together, or gives None when there are none."""
    if not counts:
        return None
    return Group(
        contracts=len(counts),
        scores=score(counts).micro,
        intervals=report_intervals(counts, RESAMPLING_SEED, DRAWS).micro,
    )


def validation_lines(report: ValidationReport) -> list[str]:
    """Writes the section as lines of Markdown."""
    lines = ["## Validation", ""]
    lines += problem_lines(report)
    lines += ["", *status_lines(report)]
    lines += ["", *change_lines(report)]
    lines += ["", *review_lines(report)]
    lines += ["", *repair_lines(report)]
    return lines


def problem_lines(report: ValidationReport) -> list[str]:
    """Writes what the checks found in the first answers, by rule."""
    lines = ["### Problems in the first answers", ""]
    if not report.problems:
        return [*lines, "The checks found nothing."]
    rows = []
    for layer, rule, severity, problems, contracts in report.problems:
        rows.append([layer, rule, severity, str(problems), str(contracts)])
    header = ["Layer", "Rule", "Severity", "Problems", "Contracts"]
    return lines + table(header, rows)


def status_lines(report: ValidationReport) -> list[str]:
    """Writes how the contracts ended, and how many of them need no reviewer."""
    attempted = report.statuses.total()
    rows = []
    for status in ("valid", "repaired", "needs_review", "failed"):
        count = report.statuses[status]
        rows.append([status, str(count), percent(count / attempted)])
    passed = report.statuses["valid"] + report.statuses["repaired"]
    lines = ["### How the contracts ended", ""]
    lines += table(["Status", "Contracts", "Share"], rows)
    lines += [
        "",
        f"**Straight-through rate: {percent(passed / attempted)}%**. {passed} of"
        f" {attempted} contracts ended valid or repaired, and need no reviewer.",
        "",
        split_line(report),
    ]
    return lines


def split_line(report: ValidationReport) -> str:
    """Says how many contracts were too long for one request, and so split."""
    if report.split_contracts == 0:
        return "Every contract was sent whole, in one request."
    return (
        f"Split into parts, as too long for one request: {report.split_contracts}"
        f" contracts, in {report.split_parts} parts, at most {report.most_parts} in"
        " one. Each part was answered and checked on its own, and the merged record"
        " checked again."
    )


def change_lines(report: ValidationReport) -> list[str]:
    """Writes the scores of the first answers next to those of the final ones."""
    compared = report.every_contract
    first, final = compared.first, compared.final
    change, intervals = compared.change, compared.change_intervals
    rows = [
        change_row("Micro", first.micro, final.micro, change.micro, intervals.micro),
        change_row("Macro", first.macro, final.macro, change.macro, intervals.macro),
    ]
    for field_type in FieldType:
        rows.append(
            change_row(
                field_type.value,
                first.scores_by_field_type[field_type],
                final.scores_by_field_type[field_type],
                change.scores_by_field_type[field_type],
                intervals.by_field_type[field_type],
            )
        )
    unchanged = 0
    for field in ALL_FIELDS:
        if first.scores_by_field[field.name] == final.scores_by_field[field.name]:
            unchanged += 1
            continue
        rows.append(
            change_row(
                f"`{field.name}`",
                first.scores_by_field[field.name],
                final.scores_by_field[field.name],
                change.scores_by_field[field.name],
                intervals.by_field[field.name],
            )
        )
    repaired = report.repaired_contracts
    if repaired is not None:
        rows.append(
            change_row(
                "Micro, only the contracts with a repair",
                repaired.first.micro,
                repaired.final.micro,
                repaired.change.micro,
                repaired.change_intervals.micro,
            )
        )
    header = ["", "First P / R / F1", "Final P / R / F1"]
    header += ["Change of precision", "Change of recall", "Change of F1"]
    return [
        "### First answers against final ones",
        "",
        "A contract with no repair counts the same on both sides. A change is in"
        " points, final minus first, with its 95% interval over the same drawn"
        f" contracts for both. Left out: the {unchanged} of {len(ALL_FIELDS)} fields"
        " that score the same on both sides.",
        "",
        *table(header, rows),
    ]


def change_row(
    name: str, first: Scores, final: Scores, change: Scores, intervals: ScoreIntervals
) -> list[str]:
    """One line of the table of first answers against final ones."""
    return [
        name,
        three_scores(first),
        three_scores(final),
        points(change.precision, intervals.precision),
        points(change.recall, intervals.recall),
        points(change.f1, intervals.f1),
    ]


def three_scores(scores: Scores) -> str:
    """Writes precision, recall and F1 in one cell."""
    return " / ".join(
        [percent(scores.precision), percent(scores.recall), percent(scores.f1)]
    )


def points(change: float | None, interval: Interval | None) -> str:
    """Writes a change and its interval in points, such as +0.4 (-0.1 to +0.9)."""
    if change is None or interval is None:
        return "-"
    low, high = interval.low * 100, interval.high * 100
    return f"{change * 100:+.1f} ({low:+.1f} to {high:+.1f})"


def review_lines(report: ValidationReport) -> list[str]:
    """Writes the scores of the records that need review next to the others'."""
    rows = []
    groups = {"needs review": report.needs_review, "valid or repaired": report.others}
    for name, group in groups.items():
        if group is not None:
            cells = score_cells(group.scores, group.intervals)
            rows.append([name, str(group.contracts), *cells])
    header = ["Records", "Contracts", "Precision", "Recall", "F1"]
    return [
        "### Records that need review against the others",
        "",
        *table(header, rows),
        "",
        describe_flag(report.needs_review, report.others),
    ]


def describe_flag(needs_review: Group | None, others: Group | None) -> str:
    """Says whether the records that need review are clearly worse than the others.

    If they are not, a reviewer is sent to records no worse than those let through.
    """
    if needs_review is None:
        return "No record needs review, so there is nothing to compare."
    if others is None:
        return "Every record needs review, so there is nothing to compare them with."
    flagged_f1 = needs_review.intervals.f1
    others_f1 = others.intervals.f1
    too_few = needs_review.contracts < FEWEST_TO_COMPARE
    if too_few or flagged_f1 is None or others_f1 is None:
        return (
            f"Records that need review: {needs_review.contracts}. That is too few to"
            " tell whether they are worse than the others."
        )
    if flagged_f1.high < others_f1.low:
        return (
            "The records that need review are clearly worse than the others: the"
            " interval of their F1 lies below that of the others."
        )
    return (
        "The records that need review are not clearly worse than the others, so the"
        " flag is not doing its job."
    )


def repair_lines(report: ValidationReport) -> list[str]:
    """Writes what the repairs took."""
    repairs = report.repairs
    lines = ["### What the repairs took", ""]
    if repairs.answers == 0:
        return [*lines, "No repair was answered."]
    per_thousand = cost_per_thousand(repairs.cost_usd, report.statuses.total())
    lines += [
        f"- {repairs.answers} repairs answered, {repairs.calls} by a call in this run"
        f" and {repairs.answers - repairs.calls} from the cache.",
        f"- {repairs.input_tokens:,} tokens in, {repairs.cached_input_tokens:,} of them"
        f" cached by the provider, and {repairs.output_tokens:,} out.",
        f"- ${repairs.cost_usd:.4f} at list price, ${per_thousand:.2f} per 1,000"
        " contracts of the run.",
    ]
    if repairs.seconds_per_call is not None:
        lines.append(f"- {repairs.seconds_per_call:.1f} seconds for each call.")
    return lines
