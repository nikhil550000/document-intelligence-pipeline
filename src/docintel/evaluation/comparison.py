"""Compares runs on the same contracts, and names the best for its cost."""

import csv
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from docintel.domain.fields import FieldType
from docintel.evaluation.intervals import (
    DRAWS,
    RESAMPLING_SEED,
    Interval,
    IntervalReport,
    difference_intervals,
    report_intervals,
)
from docintel.evaluation.report import (
    SCORES_FILE,
    RunReport,
    compute_report,
    counts_from_file,
    percent,
    seconds,
    table,
    with_interval,
)
from docintel.evaluation.scoring import CountsByContract

# Reading a contract takes a machine's time as a model call takes tokens. Priced
# as an AWS c7i.2xlarge, 8 vCPUs and 16 GB like the machine the text was read on:
# on demand in US East, read on 2026-12-06.
MACHINE_USD_PER_HOUR = Decimal("0.357")


@dataclass(frozen=True)
class RunResult:
    """One run's scores, intervals and costs, read from its exported files."""

    name: str
    report: RunReport
    intervals: IntervalReport
    counts_by_contract: CountsByContract


@dataclass(frozen=True)
class Verdict:
    """The two runs with the best micro F1, and which of them wins."""

    best: RunResult
    next_best: RunResult
    # The best's micro F1 minus the next's, and its 95% interval.
    difference: float
    interval: Interval | None
    clearly_better: bool
    winner: RunResult


def read_run_result(folder: Path) -> RunResult:
    """Reads a reported run from its folder of result files."""
    counts_by_contract = counts_from_file(folder / SCORES_FILE)
    return RunResult(
        name=folder.name,
        report=compute_report(folder),
        intervals=report_intervals(counts_by_contract, RESAMPLING_SEED, DRAWS),
        counts_by_contract=counts_by_contract,
    )


def micro_f1(result: RunResult) -> float:
    """The run's micro F1, as 0 when it has nothing to divide by."""
    f1 = result.report.micro.scores.f1
    if f1 is None:
        return 0.0
    return f1


def cost_per_contract(result: RunResult) -> Decimal:
    """What one contract cost: the model at list price and reading its text."""
    # Cached answers are counted at list price too, so runs compare fairly.
    model_cost = result.report.cost_usd / result.report.attempted
    return model_cost + reading_cost_per_contract(result)


def reading_cost_per_contract(result: RunResult) -> Decimal:
    """What the machine time of reading one contract's text cost."""
    if result.report.parse_seconds is None:
        raise ValueError(f"{result.name} has no parser time for cost comparison")
    duration = Decimal(result.report.parse_seconds) / result.report.attempted
    return duration * MACHINE_USD_PER_HOUR / 3600


def straight_through_rate(result: RunResult) -> float:
    """The share of contracts that passed the automated checks."""
    return result.report.passed / result.report.attempted


def decide(results: list[RunResult]) -> Verdict:
    """Compares the best micro F1 with the next, on the same drawn contracts.

    When the 95% interval of the difference holds zero, the two are not clearly
    different, and the cheaper one wins.

    Raises:
        ValueError: Fewer than two runs, or runs on different contracts.
    """
    if len(results) < 2:
        raise ValueError("a comparison needs two runs or more")
    for result in results:
        if sorted(result.counts_by_contract) != sorted(results[0].counts_by_contract):
            raise ValueError(
                f"{result.name} and {results[0].name} are not on the same contracts"
            )
    ranked = sorted(results, key=micro_f1, reverse=True)
    best = ranked[0]
    next_best = ranked[1]
    intervals = difference_intervals(
        best.counts_by_contract, next_best.counts_by_contract, RESAMPLING_SEED, DRAWS
    )
    interval = intervals.micro.f1
    clearly_better = interval is not None and (interval.low > 0 or interval.high < 0)
    winner = best
    if not clearly_better and cost_per_contract(next_best) < cost_per_contract(best):
        winner = next_best
    return Verdict(
        best=best,
        next_best=next_best,
        difference=micro_f1(best) - micro_f1(next_best),
        interval=interval,
        clearly_better=clearly_better,
        winner=winner,
    )


def write_comparison(
    folder: Path, title: str, results: list[RunResult], verdict: Verdict
) -> None:
    """Writes the comparison as Markdown and as CSV into the folder."""
    folder.mkdir(parents=True, exist_ok=True)
    header = ["Run", "Contracts", "Micro F1", "Macro F1"]
    for field_type in FieldType:
        header.append(f"F1 {field_type.value}")
    header += [
        "Cost per 1,000",
        "Of it, reading",
        "Fully cached",
        "Seconds, median",
        "Seconds, 95th",
        "Straight-through",
    ]
    rows = []
    csv_rows = []
    for result in results:
        report = result.report
        intervals = result.intervals
        cells = [
            f"`{result.name}`",
            str(report.attempted),
            with_interval(report.micro.scores.f1, intervals.micro.f1),
            with_interval(report.macro.f1, intervals.macro.f1),
        ]
        type_f1s = []
        for line in report.by_field_type:
            type_interval = intervals.by_field_type[FieldType(line.name)].f1
            cells.append(with_interval(line.scores.f1, type_interval))
            type_f1s.append(line.scores.f1)
        per_thousand = cost_per_contract(result) * 1000
        reading_per_thousand = reading_cost_per_contract(result) * 1000
        straight_through = straight_through_rate(result)
        cells += [
            f"${per_thousand:.2f}",
            f"${reading_per_thousand:.2f}",
            str(report.cached),
            seconds(report.seconds_median),
            seconds(report.seconds_95th),
            f"{percent(straight_through)}%",
        ]
        rows.append(cells)
        csv_rows.append(
            [
                result.name,
                report.attempted,
                report.micro.scores.f1,
                report.macro.f1,
                *type_f1s,
                per_thousand,
                reading_per_thousand,
                report.cached,
                report.seconds_median,
                report.seconds_95th,
                straight_through,
            ]
        )

    lines = [f"# {title}", ""]
    lines += table(header, rows)
    lines += [
        "",
        "F1 in percent, with its 95% interval from the contracts drawn again."
        " Cost per 1,000 contracts: the model at list price, for every answer,"
        " cached or not, and the machine time of reading the text, at"
        f" ${MACHINE_USD_PER_HOUR} an hour. Times include parsing and cover only"
        " records with at least one new model call. A dash means none."
        " Straight-through is the share passing automated checks.",
        "",
        "## Winner",
        "",
    ]
    lines += verdict_lines(verdict)
    (folder / "comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    csv_header = ["run", "contracts", "micro_f1", "macro_f1"]
    for field_type in FieldType:
        csv_header.append(f"f1_{field_type.value}")
    csv_header += [
        "cost_per_thousand_usd",
        "reading_per_thousand_usd",
        "fully_cached",
        "uncached_seconds_median",
        "uncached_seconds_95th",
        "straight_through_rate",
    ]
    with (folder / "comparison.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(csv_header)
        writer.writerows(csv_rows)


def verdict_lines(verdict: Verdict) -> list[str]:
    """Says which run wins, and why, in words."""
    interval_text = "no interval"
    if verdict.interval is not None:
        interval_text = (
            f"95% interval {percent(verdict.interval.low)}"
            f" to {percent(verdict.interval.high)}"
        )
    lines = [
        f"The best micro F1 is `{verdict.best.name}`'s, ahead of"
        f" `{verdict.next_best.name}` by {percent(verdict.difference)} points"
        f" ({interval_text}, on the same drawn contracts).",
        "",
    ]
    if verdict.clearly_better:
        lines.append(
            f"The interval does not hold zero, so **`{verdict.winner.name}` wins**"
            " on F1."
        )
    else:
        lines.append(
            "The interval holds zero, so the two are not clearly different, and the"
            f" cheaper one wins: **`{verdict.winner.name}`**, at"
            f" ${cost_per_contract(verdict.winner) * 1000:.2f} per 1,000 contracts."
        )
    return lines
