"""What a cascade would give: a cheap model first, a stronger one only where needed.

Worked out from two finished runs on the same contracts, at no model cost: each
contract keeps the cheap run's record unless it would go to a reviewer, and then
takes the stronger run's.
"""

import csv
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

import duckdb

from docintel.evaluation.comparison import (
    MACHINE_USD_PER_HOUR,
    RunResult,
    cost_per_contract,
    micro_f1,
    read_run_result,
    straight_through_rate,
)
from docintel.evaluation.intervals import (
    DRAWS,
    RESAMPLING_SEED,
    Interval,
    difference_intervals,
    report_intervals,
)
from docintel.evaluation.metrics import add_up_by_field, score_report
from docintel.evaluation.report import (
    CONTRACTS_FILE,
    percent,
    table,
    with_interval,
)
from docintel.evaluation.scoring import CountsByContract

# A contract that ended any other way needs a reviewer, so it is sent on.
PASSED_STATUSES = ("valid", "repaired")


@dataclass(frozen=True)
class ContractOutcome:
    """How one contract of a run ended, and what it cost."""

    status: str
    cost_usd: Decimal
    parse_seconds: float


@dataclass(frozen=True)
class Cascade:
    """The cheap run, the stronger run, and the two combined."""

    cheap: RunResult
    strong: RunResult
    counts_by_contract: CountsByContract
    contracts: int
    sent_on: int
    passed: int
    cost_usd: Decimal
    micro_f1: float
    interval: Interval | None
    # The cascade's micro F1 minus the stronger run's, and its 95% interval.
    difference: float
    difference_interval: Interval | None


def read_outcomes(folder: Path) -> dict[str, ContractOutcome]:
    """Reads each contract's status and cost from a run's exported files."""
    with duckdb.connect() as database:
        rows = database.execute(
            "SELECT contract, status, cost_usd, parse_seconds"
            " FROM read_parquet($contracts)",
            {"contracts": (folder / CONTRACTS_FILE).as_posix()},
        ).fetchall()
    outcomes = {}
    for contract, status, cost_usd, parse_seconds in rows:
        outcomes[contract] = ContractOutcome(status, cost_usd, parse_seconds)
    return outcomes


def combine(cheap_folder: Path, strong_folder: Path) -> Cascade:
    """Takes the cheap run's record of each contract unless it needs a reviewer.

    Both runs read the same text, so it is read once: its machine time is the
    cheap run's.

    Raises:
        ValueError: The runs are not on the same contracts.
    """
    cheap = read_run_result(cheap_folder)
    strong = read_run_result(strong_folder)
    cheap_outcomes = read_outcomes(cheap_folder)
    strong_outcomes = read_outcomes(strong_folder)
    if sorted(cheap_outcomes) != sorted(strong_outcomes):
        raise ValueError(
            f"{cheap.name} and {strong.name} are not on the same contracts"
        )

    counts_by_contract: CountsByContract = {}
    sent_on = 0
    passed = 0
    cost_usd = Decimal(0)
    parse_seconds = 0.0
    for contract, outcome in cheap_outcomes.items():
        cost_usd += outcome.cost_usd
        parse_seconds += outcome.parse_seconds
        source = cheap.counts_by_contract
        final_status = outcome.status
        if outcome.status not in PASSED_STATUSES:
            sent_on += 1
            cost_usd += strong_outcomes[contract].cost_usd
            source = strong.counts_by_contract
            final_status = strong_outcomes[contract].status
        if final_status in PASSED_STATUSES:
            passed += 1
        # A contract whose every field is left out of scoring has no counts.
        if contract in source:
            counts_by_contract[contract] = source[contract]
    cost_usd += Decimal(parse_seconds) * MACHINE_USD_PER_HOUR / 3600

    f1 = score_report(add_up_by_field(list(counts_by_contract.values()))).micro.f1
    if f1 is None:
        f1 = 0.0
    intervals = report_intervals(counts_by_contract, RESAMPLING_SEED, DRAWS)
    differences = difference_intervals(
        counts_by_contract, strong.counts_by_contract, RESAMPLING_SEED, DRAWS
    )
    return Cascade(
        cheap=cheap,
        strong=strong,
        counts_by_contract=counts_by_contract,
        contracts=len(cheap_outcomes),
        sent_on=sent_on,
        passed=passed,
        cost_usd=cost_usd,
        micro_f1=f1,
        interval=intervals.micro.f1,
        difference=f1 - micro_f1(strong),
        difference_interval=differences.micro.f1,
    )


def write_cascades(folder: Path, title: str, cascades: list[Cascade]) -> None:
    """Writes each cascade next to its two runs, as Markdown and as CSV."""
    folder.mkdir(parents=True, exist_ok=True)
    header = [
        "Configuration",
        "Micro F1",
        "Sent on",
        "Cost per 1,000",
        "Straight-through",
    ]
    rows = []
    csv_rows = []
    for cascade in cascades:
        for run in (cascade.cheap, cascade.strong):
            per_thousand = cost_per_contract(run) * 1000
            straight_through = straight_through_rate(run)
            rows.append(
                [
                    f"`{run.name}` alone",
                    with_interval(run.report.micro.scores.f1, run.intervals.micro.f1),
                    "-",
                    f"${per_thousand:.2f}",
                    f"{percent(straight_through)}%",
                ]
            )
            csv_rows.append(
                [run.name, "", micro_f1(run), "", per_thousand, straight_through]
            )
        per_thousand = cascade.cost_usd / cascade.contracts * 1000
        straight_through = cascade.passed / cascade.contracts
        rows.append(
            [
                f"`{cascade.cheap.name}`, then `{cascade.strong.name}`",
                with_interval(cascade.micro_f1, cascade.interval),
                f"{cascade.sent_on} of {cascade.contracts}",
                f"${per_thousand:.2f}",
                f"{percent(straight_through)}%",
            ]
        )
        csv_rows.append(
            [
                cascade.cheap.name,
                cascade.strong.name,
                cascade.micro_f1,
                cascade.sent_on,
                per_thousand,
                straight_through,
            ]
        )

    lines = [f"# {title}", ""]
    lines += table(header, rows)
    lines += [
        "",
        "A cascade sends every contract to the first model and only those that"
        " would go to a reviewer (for review, or failed) to the second, whose"
        " record is then kept. Worked out from the two runs' stored results, with"
        " no new call. Its cost is the first model's for every contract, the"
        " second's for those sent on, and the machine time of reading each text"
        " once. F1 in percent, with its 95% interval from the contracts drawn"
        " again.",
        "",
    ]
    for cascade in cascades:
        lines.append(difference_line(cascade))
    (folder / "cascade.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    with (folder / "cascade.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(
            [
                "first",
                "then",
                "micro_f1",
                "sent_on",
                "cost_per_thousand_usd",
                "straight_through_rate",
            ]
        )
        writer.writerows(csv_rows)


def difference_line(cascade: Cascade) -> str:
    """Says how far the cascade is from the stronger run alone, in words."""
    interval_text = "no interval"
    if cascade.difference_interval is not None:
        interval_text = (
            f"95% interval {percent(cascade.difference_interval.low)}"
            f" to {percent(cascade.difference_interval.high)}"
        )
    return (
        f"- `{cascade.cheap.name}`, then `{cascade.strong.name}`: micro F1"
        f" {percent(cascade.difference)} points from `{cascade.strong.name}` alone"
        f" ({interval_text}, on the same drawn contracts)."
    )
