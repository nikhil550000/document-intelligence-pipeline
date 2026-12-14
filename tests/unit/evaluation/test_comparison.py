"""Tests for comparing runs and naming a winner, on made-up runs scored by hand."""

from decimal import Decimal
from pathlib import Path

import pytest

from docintel.domain.fields import ALL_FIELDS
from docintel.evaluation.comparison import (
    cost_per_contract,
    decide,
    read_run_result,
    straight_through_rate,
    write_comparison,
)
from docintel.evaluation.report import ContractResult, ScoreRow, export_run

CONTRACTS = [f"{number:02}.pdf" for number in range(20)]


def write_run(
    folder: Path,
    governing_law: dict[str, tuple[int, int, int]],
    cost_usd: str,
    status: str = "valid",
    parse_seconds: float = 0.0,
) -> Path:
    """Exports a run whose only counts are those of governing law, by contract."""
    scores: list[ScoreRow] = []
    results = []
    for contract, counts in governing_law.items():
        for field in ALL_FIELDS:
            field_counts = (0, 0, 0)
            if field.name == "governing_law":
                field_counts = counts
            scores.append((contract, field.name, *field_counts, None))
        results.append(
            ContractResult(
                contract=contract,
                status=status,
                answered=True,
                reason=None,
                parts=1,
                from_cache=True,
                input_tokens=1000,
                cached_input_tokens=0,
                output_tokens=100,
                cost_usd=Decimal(cost_usd),
                parse_seconds=parse_seconds,
                total_seconds=2.0,
            )
        )
    export_run(folder, scores, scores, results, [], [])
    return folder


def every_contract(counts: tuple[int, int, int]) -> dict[str, tuple[int, int, int]]:
    """The same governing law counts for each of the twenty contracts."""
    by_contract = {}
    for contract in CONTRACTS:
        by_contract[contract] = counts
    return by_contract


def test_a_clearly_better_run_wins_though_it_costs_more(tmp_path: Path) -> None:
    """Right on every contract against wrong on every one: zero is far outside."""
    right = write_run(tmp_path / "right", every_contract((1, 0, 0)), "0.0100")
    wrong = write_run(tmp_path / "wrong", every_contract((0, 1, 1)), "0.0010")

    verdict = decide([read_run_result(wrong), read_run_result(right)])

    assert verdict.best.name == "right"
    assert verdict.next_best.name == "wrong"
    assert verdict.difference == 1.0
    assert verdict.clearly_better
    assert verdict.winner.name == "right"


def test_two_runs_not_clearly_different_are_won_by_the_cheaper(
    tmp_path: Path,
) -> None:
    """One contract apart out of twenty: the interval of the difference holds zero."""
    counts = every_contract((1, 0, 0))
    dearer = write_run(tmp_path / "dearer", counts, "0.0100")
    counts["00.pdf"] = (0, 1, 1)
    cheaper = write_run(tmp_path / "cheaper", counts, "0.0010")

    verdict = decide([read_run_result(dearer), read_run_result(cheaper)])

    assert verdict.best.name == "dearer"
    assert verdict.interval is not None
    assert verdict.interval.low <= 0 <= verdict.interval.high
    assert not verdict.clearly_better
    assert verdict.winner.name == "cheaper"


def test_runs_on_different_contracts_are_refused(tmp_path: Path) -> None:
    """A difference between other contracts would not be a difference of the runs."""
    counts = every_contract((1, 0, 0))
    first = write_run(tmp_path / "first", counts, "0.0010")
    counts.pop("00.pdf")
    second = write_run(tmp_path / "second", counts, "0.0010")

    with pytest.raises(ValueError, match="not on the same contracts"):
        decide([read_run_result(first), read_run_result(second)])
    with pytest.raises(ValueError, match="two runs or more"):
        decide([read_run_result(first)])


def test_the_comparison_is_written_with_each_runs_figures(tmp_path: Path) -> None:
    """Twenty contracts at $0.002 each is $2.00 per 1,000; all need review: 0%."""
    flagged = write_run(
        tmp_path / "flagged", every_contract((1, 0, 0)), "0.0020", "needs_review"
    )
    plain = write_run(tmp_path / "plain", every_contract((0, 1, 1)), "0.0010")
    results = [read_run_result(flagged), read_run_result(plain)]

    write_comparison(tmp_path / "e1", "E1", results, decide(results))

    markdown = (tmp_path / "e1" / "comparison.md").read_text(encoding="utf-8")
    assert "| `flagged` | 20 | 100.0 (100.0 to 100.0) |" in markdown
    assert "| $2.00 | $0.00 | 20 | - | - | 0.0% |" in markdown
    assert "**`flagged` wins**" in markdown
    csv_lines = (tmp_path / "e1" / "comparison.csv").read_text().splitlines()
    assert csv_lines[0].startswith("run,contracts,micro_f1,macro_f1,f1_text,")
    assert "cost_per_thousand_usd,reading_per_thousand_usd," in csv_lines[0]
    assert csv_lines[2].startswith("plain,20,0.0,")
    assert straight_through_rate(results[0]) == 0.0
    assert straight_through_rate(results[1]) == 1.0


def test_reading_time_counts_in_the_cost(tmp_path: Path) -> None:
    """Fewer tokens do not win when reading the text took an hour of machine time.

    One hour of reading over 20 contracts is $0.357 / 20, about $0.018 each, far
    more than the $0.001 the cheaper model call saves.
    """
    counts = every_contract((1, 0, 0))
    slow_reader = write_run(tmp_path / "slow", counts, "0.0010", parse_seconds=180.0)
    fast_reader = write_run(tmp_path / "fast", counts, "0.0020")

    verdict = decide([read_run_result(slow_reader), read_run_result(fast_reader)])

    assert not verdict.clearly_better
    assert verdict.winner.name == "fast"
    assert cost_per_contract(read_run_result(slow_reader)) == Decimal("0.018850")
