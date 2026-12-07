"""Tests for the cascade worked out from two runs, on made-up runs scored by hand."""

from decimal import Decimal
from pathlib import Path

import pytest

from docintel.domain.fields import ALL_FIELDS
from docintel.evaluation.cascade import combine, write_cascades
from docintel.evaluation.report import ContractResult, ScoreRow, export_run

RIGHT = (1, 0, 0)
WRONG = (0, 1, 1)
MISSED = (0, 0, 1)


def write_run(
    folder: Path,
    contracts: dict[str, tuple[tuple[int, int, int], str]],
    cost_usd: str,
    parse_seconds: float,
) -> Path:
    """Exports a run with only governing law counted, and each contract's status."""
    scores: list[ScoreRow] = []
    results = []
    for contract, (counts, status) in contracts.items():
        for field in ALL_FIELDS:
            field_counts = (0, 0, 0)
            if field.name == "governing_law":
                field_counts = counts
            scores.append((contract, field.name, *field_counts, None))
        results.append(
            ContractResult(
                contract=contract,
                status=status,
                answered=status != "failed",
                reason=None,
                parts=None if status == "failed" else 1,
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


def cheap_run(folder: Path) -> Path:
    """Two contracts pass, one goes to review and one failed, at $0.001 each."""
    contracts = {
        "a.pdf": (RIGHT, "valid"),
        "b.pdf": (RIGHT, "repaired"),
        "c.pdf": (WRONG, "needs_review"),
        "d.pdf": (MISSED, "failed"),
    }
    return write_run(folder, contracts, "0.001", parse_seconds=3600.0)


def test_only_the_contracts_needing_review_take_the_stronger_record(
    tmp_path: Path,
) -> None:
    """Contracts c and d are sent on and right there; a and b keep the cheap record.

    Cost: 4 x $0.001 + 2 x $0.010 for the models, and 4 hours of reading once,
    at $0.357 an hour; the stronger run's reading time is not counted again.
    """
    strong_contracts = {
        "a.pdf": (WRONG, "valid"),
        "b.pdf": (WRONG, "valid"),
        "c.pdf": (RIGHT, "valid"),
        "d.pdf": (RIGHT, "needs_review"),
    }
    strong = write_run(tmp_path / "strong", strong_contracts, "0.010", 7200.0)

    cascade = combine(cheap_run(tmp_path / "cheap"), strong)

    assert cascade.contracts == 4
    assert cascade.sent_on == 2
    assert cascade.passed == 3
    assert cascade.cost_usd == Decimal("0.024") + 4 * Decimal("0.357")
    assert cascade.micro_f1 == 1.0
    # The stronger run alone: 2 right, 2 wrong, so F1 = 2 x 2 / (2 x 2 + 2 + 2).
    assert cascade.difference == 0.5


def test_the_table_shows_both_runs_and_the_cascade(tmp_path: Path) -> None:
    """The cascade's row: 2 of 4 sent on, $363.00 per 1,000, 75% straight through."""
    strong_contracts = {
        "a.pdf": (RIGHT, "valid"),
        "b.pdf": (RIGHT, "valid"),
        "c.pdf": (RIGHT, "valid"),
        "d.pdf": (RIGHT, "needs_review"),
    }
    strong = write_run(tmp_path / "strong", strong_contracts, "0.010", 0.0)
    cascade = combine(cheap_run(tmp_path / "cheap"), strong)

    write_cascades(tmp_path / "out", "Cascades", [cascade])

    markdown = (tmp_path / "out" / "cascade.md").read_text(encoding="utf-8")
    assert "| `cheap` alone |" in markdown
    assert "| `strong` alone |" in markdown
    assert "| `cheap`, then `strong` | 100.0" in markdown
    assert "| 2 of 4 | $363.00 | 75.0% |" in markdown
    assert "micro F1 +0.0 (+0.0 to +0.0) points against `strong` alone" in markdown
    csv_lines = (tmp_path / "out" / "cascade.csv").read_text(encoding="utf-8")
    assert "cheap,strong,1.0,2," in csv_lines


def test_runs_on_different_contracts_are_refused(tmp_path: Path) -> None:
    """A contract the stronger run never saw could not be sent on to it."""
    strong = write_run(tmp_path / "strong", {"a.pdf": (RIGHT, "valid")}, "0.010", 0.0)

    with pytest.raises(ValueError, match="not on the same contracts"):
        combine(cheap_run(tmp_path / "cheap"), strong)
