"""Tests for the result files and the report computed from them."""

import random
from dataclasses import replace
from decimal import Decimal
from pathlib import Path

import pytest

from docintel.domain.fields import ALL_FIELDS, FieldType
from docintel.evaluation.metrics import add_up_by_field, score_report
from docintel.evaluation.report import (
    ContractResult,
    CountsByContract,
    OutputRow,
    ScoreRow,
    compute_report,
    export_run,
    intervals_from_files,
    write_report,
)
from docintel.evaluation.scoring import Counts


def made_up_run(contracts: int, seed: int) -> tuple[list[ScoreRow], CountsByContract]:
    """Counts for every field of some contracts: as score rows, and by contract."""
    generator = random.Random(seed)
    rows: list[ScoreRow] = []
    by_contract: CountsByContract = {}
    for number in range(contracts):
        contract = f"contract_{number}.pdf"
        by_contract[contract] = {}
        for field in ALL_FIELDS:
            # A few fields are skipped, and some are never answered or never found.
            if generator.random() < 0.05:
                rows.append((contract, field.name, 0, 0, 0, "redacted"))
                continue
            counts = Counts(
                generator.choice([0, 0, 1, 1, 2]) if field.name != "insurance" else 0,
                generator.choice([0, 0, 0, 1]),
                generator.choice([0, 0, 1]) if field.name != "audit_rights" else 0,
            )
            rows.append(
                (
                    contract,
                    field.name,
                    counts.true_positives,
                    counts.false_positives,
                    counts.false_negatives,
                    None,
                )
            )
            by_contract[contract][field.name] = counts
    return rows, by_contract


def contract_results(names: list[str]) -> list[ContractResult]:
    """Every contract answered, but the first, which failed."""
    results = []
    for number, name in enumerate(names):
        results.append(
            ContractResult(
                contract=name,
                status="failed" if number == 0 else "valid",
                answered=number != 0,
                reason="timed out on the last of 4 attempts" if number == 0 else None,
                parts=None if number == 0 else 1,
                from_cache=number % 2 == 0,
                input_tokens=1000,
                cached_input_tokens=200,
                output_tokens=100,
                cost_usd=Decimal("0.0010"),
                parse_seconds=0.0,
                total_seconds=float(number),
            )
        )
    return results


def first_outputs(names: list[str]) -> list[OutputRow]:
    """The answer of each contract, every other one of them from the cache."""
    rows: list[OutputRow] = []
    for number, name in enumerate(names):
        from_cache = number % 2 == 0
        cost = Decimal("0.0010")
        rows.append((name, "first", True, from_cache, 1000, 200, 100, cost, 1.0))
    return rows


def export(folder: Path, rows: list[ScoreRow], results: list[ContractResult]) -> None:
    """Writes the files of a run with no repairs, where the checks found nothing."""
    names = [result.contract for result in results]
    export_run(folder, rows, rows, results, first_outputs(names), [])


def test_export_preserves_scores_and_field_order(
    tmp_path: Path,
) -> None:
    """Round-trip a mixed run including skips and fields with undefined scores."""
    rows, by_contract = made_up_run(contracts=60, seed=7)
    export(tmp_path, rows, contract_results(list(by_contract)))

    saved = compute_report(tmp_path)
    expected = score_report(add_up_by_field(list(by_contract.values())))

    assert [line.name for line in saved.by_field] == [
        field.name for field in ALL_FIELDS
    ]
    for line in saved.by_field:
        assert line.scores == expected.scores_by_field[line.name], line.name
    for line in saved.by_field_type:
        assert line.scores == expected.scores_by_field_type[FieldType(line.name)]
    assert saved.micro.scores == expected.micro
    assert saved.macro.precision == pytest.approx(expected.macro.precision)
    assert saved.macro.recall == pytest.approx(expected.macro.recall)
    assert saved.macro.f1 == pytest.approx(expected.macro.f1)


def test_passing_checks_can_still_leave_wrong_answers(tmp_path: Path) -> None:
    """One of three accepted contracts disagrees, even with two wrong fields."""
    names = ["failed", "right", "wrong", "fixed"]
    results = contract_results(names)
    results[-1] = replace(results[-1], status="repaired")
    rows: list[ScoreRow] = []
    for name in names:
        for field in ALL_FIELDS:
            wrong = name == "wrong" and field.name in {"insurance", "audit_rights"}
            skip = "redacted" if field.name == "effective_date" else None
            rows.append(
                (
                    name,
                    field.name,
                    0,
                    int(wrong),
                    int(name == "failed" and not skip),
                    skip,
                )
            )
    export(tmp_path, rows, results)
    report = compute_report(tmp_path)
    assert (report.passed, report.disagreements) == (3, 1)


@pytest.mark.parametrize("duplicate", [True, False])
def test_incomplete_or_duplicate_scores_are_rejected(
    tmp_path: Path, duplicate: bool
) -> None:
    """A saved run must cover each field exactly once per contract."""
    rows, counts = made_up_run(2, seed=42)
    bad = rows[:-1] + ([rows[0]] if duplicate else [])
    export(tmp_path, bad, contract_results(list(counts)))
    with pytest.raises(ValueError, match="field"):
        compute_report(tmp_path)


def test_skipped_fields_cannot_contribute_matches(tmp_path: Path) -> None:
    """A skip must not conceal conflicting counts in an export."""
    rows, counts = made_up_run(1, seed=42)
    contract, field, *_ = rows[0]
    rows[0] = (contract, field, 1, 0, 0, "redacted")
    export(tmp_path, rows, contract_results(list(counts)))
    with pytest.raises(ValueError, match="Skipped field"):
        compute_report(tmp_path)


def test_the_report_counts_contracts_skips_and_cost(tmp_path: Path) -> None:
    """Answered out of attempted, the failure's reason, the skips and the money."""
    rows, by_contract = made_up_run(contracts=10, seed=3)
    export(tmp_path, rows, contract_results(list(by_contract)))

    report = compute_report(tmp_path)

    assert (report.attempted, report.answered) == (10, 9)
    assert report.statuses == {"failed": 1, "valid": 9}
    assert report.unanswered == [
        ("contract_0.pdf", "failed", "timed out on the last of 4 attempts")
    ]
    skipped = 0
    for row in rows:
        if row[5] is not None:
            skipped += 1
    assert sum(count for _, _, count in report.skips) == skipped
    assert report.cost_usd == Decimal("0.0100")
    assert report.spent_usd == Decimal("0.0050")
    assert report.cached == 5
    assert report.seconds_median == 5.0


def test_a_repair_called_for_a_cached_answer_is_counted_as_spent(
    tmp_path: Path,
) -> None:
    """What a run spent is added up by answer, not by contract."""
    rows, by_contract = made_up_run(contracts=1, seed=3)
    outputs: list[OutputRow] = [
        ("a.pdf", "first", False, True, 1000, 0, 100, Decimal("0.0010"), 0.1),
        ("a.pdf", "repair", True, False, 1200, 0, 100, Decimal("0.0007"), 3.0),
    ]
    results = contract_results(list(by_contract))

    export_run(tmp_path, rows, rows, results, outputs, [])

    assert compute_report(tmp_path).spent_usd == Decimal("0.0007")


def test_a_reason_is_exported_as_it_is_whatever_it_holds(tmp_path: Path) -> None:
    """A provider's refusal can have quotes, commas and line breaks in it."""
    reason = 'refused: "too long",\nsee\r\nthe manual'
    rows, by_contract = made_up_run(contracts=1, seed=3)
    results = [
        replace(result, reason=reason) for result in contract_results(list(by_contract))
    ]

    export(tmp_path, rows, results)

    assert compute_report(tmp_path).unanswered == [("contract_0.pdf", "failed", reason)]


def test_the_report_is_written_as_markdown_and_csv(tmp_path: Path) -> None:
    """Both files hold every field, with intervals, next to the result files."""
    rows, by_contract = made_up_run(contracts=20, seed=5)
    export(tmp_path, rows, contract_results(list(by_contract)))

    write_report(
        tmp_path,
        "a configuration on dev",
        ["Run of a made-up configuration."],
        compute_report(tmp_path),
        intervals_from_files(tmp_path),
        ["## Validation", "", "What the checks found."],
    )

    markdown = (tmp_path / "report.md").read_text(encoding="utf-8")
    assert markdown.startswith("# a configuration on dev\n")
    assert "Contracts answered: **19 of 20**" in markdown
    assert "timed out on the last of 4 attempts" in markdown
    assert markdown.endswith("\n\n## Validation\n\nWhat the checks found.\n")
    for field in ALL_FIELDS:
        assert f"| `{field.name}` |" in markdown
    csv_lines = (tmp_path / "report.csv").read_text(encoding="utf-8").splitlines()
    # A header, 41 fields, 6 field types, micro and macro.
    assert len(csv_lines) == 1 + 41 + 6 + 2
    assert sorted(path.name for path in tmp_path.iterdir()) == [
        "contracts.parquet",
        "first_scores.parquet",
        "outputs.parquet",
        "problems.parquet",
        "report.csv",
        "report.md",
        "scores.parquet",
    ]
