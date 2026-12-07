"""Tests for the report's section on validation, on made-up runs scored by hand."""

from decimal import Decimal
from pathlib import Path

import pytest

from docintel.domain.fields import ALL_FIELDS, FieldType
from docintel.evaluation.intervals import Interval, ScoreIntervals
from docintel.evaluation.metrics import Scores
from docintel.evaluation.report import (
    ContractResult,
    OutputRow,
    ProblemRow,
    ScoreRow,
    export_run,
)
from docintel.evaluation.validation_report import (
    Group,
    compute_validation,
    describe_flag,
    validation_lines,
)

# The counts of the fields that have any: for each contract and field, the true
# positives, the false positives and the false negatives.
type CountsByField = dict[str, tuple[int, int, int]]


def score_rows(counts_by_contract: dict[str, CountsByField]) -> list[ScoreRow]:
    """A row for every field of every contract; a field not named has no counts."""
    rows: list[ScoreRow] = []
    for contract, counts_by_field in counts_by_contract.items():
        for field in ALL_FIELDS:
            counts = counts_by_field.get(field.name, (0, 0, 0))
            rows.append((contract, field.name, *counts, None))
    return rows


def contract_results(statuses: dict[str, str]) -> list[ContractResult]:
    """A result for each contract, with made-up numbers; a failure has no answer."""
    results = []
    for contract, status in statuses.items():
        failed = status == "failed"
        results.append(
            ContractResult(
                contract=contract,
                status=status,
                answered=not failed,
                reason="timed out" if failed else None,
                parts=None if failed else PARTS.get(contract, 1),
                from_cache=False,
                input_tokens=1000,
                cached_input_tokens=200,
                output_tokens=100,
                cost_usd=Decimal("0.0010"),
                parse_seconds=0.0,
                total_seconds=1.0,
            )
        )
    return results


def output(contract: str, kind: str, from_cache: bool, seconds: float) -> OutputRow:
    """One output of a thousand tokens, 200 of them cached, and a hundred written."""
    cost = Decimal("0.0010")
    return (contract, kind, True, from_cache, 1000, 200, 100, cost, seconds)


# Five contracts. The repair corrects the governing law of b, and changes nothing in
# c, which still has an error. The calls for d all failed. CUAD has nothing in e.
# c was answered in three parts and e in two.
PARTS = {"c.pdf": 3, "e.pdf": 2}
STATUSES = {
    "a.pdf": "valid",
    "b.pdf": "repaired",
    "c.pdf": "needs_review",
    "d.pdf": "failed",
    "e.pdf": "repaired",
}
FIRST: dict[str, CountsByField] = {
    "a.pdf": {"governing_law": (1, 0, 0), "non_compete": (1, 0, 0)},
    "b.pdf": {"governing_law": (0, 1, 1), "non_compete": (1, 0, 0)},
    "c.pdf": {"governing_law": (1, 0, 0), "non_compete": (0, 1, 0)},
    "d.pdf": {"governing_law": (0, 0, 1), "non_compete": (0, 0, 1)},
    "e.pdf": {},
}
FINAL = {
    **FIRST,
    "b.pdf": {"governing_law": (1, 0, 0), "non_compete": (1, 0, 0)},
}
OUTPUTS = [
    output("a.pdf", "first", False, 1.0),
    output("b.pdf", "first", False, 1.0),
    output("b.pdf", "repair", False, 4.0),
    output("c.pdf", "first", True, 0.1),
    output("c.pdf", "repair", True, 0.1),
    output("e.pdf", "first", True, 0.1),
    output("e.pdf", "repair", True, 0.1),
]
PROBLEMS: list[ProblemRow] = [
    ("a.pdf", "first", "consistency", "fewer_than_two_parties", "parties", "warning"),
    ("b.pdf", "first", "grounding", "quote_not_found", "governing_law", "error"),
    ("b.pdf", "first", "grounding", "quote_not_found", "insurance", "error"),
    ("c.pdf", "first", "consistency", "clause_without_quote", "insurance", "error"),
    ("c.pdf", "first", "grounding", "quote_not_found", "non_compete", "error"),
    ("c.pdf", "repair", "grounding", "quote_not_found", "non_compete", "error"),
]


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    """The result files of the five contracts."""
    export_run(
        tmp_path,
        score_rows(FINAL),
        score_rows(FIRST),
        contract_results(STATUSES),
        OUTPUTS,
        PROBLEMS,
    )
    return tmp_path


def test_the_first_and_the_final_answers_are_scored_over_every_contract(
    folder: Path,
) -> None:
    """The contract whose calls failed counts as missed on both sides."""
    compared = compute_validation(folder).every_contract

    # First: 4 right, 2 wrong, 3 missed. Final: 5 right, 1 wrong, 2 missed.
    assert compared.first.micro == Scores(4 / 6, 4 / 7, 8 / 13)
    assert compared.final.micro == Scores(5 / 6, 5 / 7, 10 / 13)
    assert compared.change.micro.f1 == pytest.approx(2 / 13)
    law = FieldType.JURISDICTION
    assert compared.first.scores_by_field_type[law] == Scores(2 / 3, 2 / 4, 4 / 7)
    assert compared.final.scores_by_field_type[law] == Scores(1.0, 3 / 4, 6 / 7)
    assert compared.first.scores_by_field["non_compete"] == Scores(2 / 3, 2 / 3, 2 / 3)
    assert compared.final.scores_by_field["non_compete"] == Scores(2 / 3, 2 / 3, 2 / 3)


def test_the_contracts_with_a_repair_are_also_compared_on_their_own(
    folder: Path,
) -> None:
    """Those are b, whose repair helped, and c and e, where it changed nothing."""
    compared = compute_validation(folder).repaired_contracts

    assert compared is not None
    # First: 2 right, 2 wrong, 1 missed. Final: 3 right, 1 wrong, none missed.
    assert compared.first.micro == Scores(2 / 4, 2 / 3, 4 / 7)
    assert compared.final.micro == Scores(3 / 4, 1.0, 6 / 7)


def test_the_change_has_an_interval_over_the_same_contracts_for_both(
    tmp_path: Path,
) -> None:
    """Every contract goes from all wrong to all right, so every draw changes by 100."""
    names = ["a.pdf", "b.pdf", "c.pdf"]
    wrong: CountsByField = {"governing_law": (0, 1, 1)}
    right: CountsByField = {"governing_law": (1, 0, 0)}
    export_run(
        tmp_path,
        score_rows(dict.fromkeys(names, right)),
        score_rows(dict.fromkeys(names, wrong)),
        contract_results(dict.fromkeys(names, "repaired")),
        [output(name, "repair", False, 1.0) for name in names],
        [],
    )

    change = compute_validation(tmp_path).every_contract.change_intervals

    assert change.micro.f1 == Interval(low=1.0, high=1.0, draws=1000)


def test_the_problems_of_the_first_answers_are_counted_by_rule(folder: Path) -> None:
    """Errors first, then warnings; those of the repairs are not counted again."""
    assert compute_validation(folder).problems == [
        ("consistency", "clause_without_quote", "error", 1, 1),
        ("grounding", "quote_not_found", "error", 3, 2),
        ("consistency", "fewer_than_two_parties", "warning", 1, 1),
    ]


def test_the_records_that_need_review_are_scored_apart_from_the_others(
    folder: Path,
) -> None:
    """The contract whose calls failed has no record, so it is in neither part."""
    report = compute_validation(folder)

    assert report.needs_review is not None
    assert report.needs_review.contracts == 1
    assert report.needs_review.scores == Scores(1 / 2, 1.0, 2 / 3)
    assert report.others is not None
    assert report.others.contracts == 3
    assert report.others.scores == Scores(1.0, 1.0, 1.0)


def test_what_the_repairs_took_is_added_up(folder: Path) -> None:
    """Three answers, two of them from the cache, which took no call and no time."""
    repairs = compute_validation(folder).repairs

    assert repairs.answers == 3
    assert repairs.calls == 1
    assert repairs.input_tokens == 3000
    assert repairs.cached_input_tokens == 600
    assert repairs.output_tokens == 300
    assert repairs.cost_usd == Decimal("0.0030")
    assert repairs.seconds_per_call == 4.0


def test_the_section_says_what_was_computed(folder: Path) -> None:
    """Every number a reader needs is in the Markdown, under its heading."""
    markdown = "\n".join(validation_lines(compute_validation(folder)))

    assert "| grounding | quote_not_found | error | 3 | 2 |" in markdown
    assert "| needs_review | 1 | 20.0 |" in markdown
    assert "**Straight-through rate: 60.0%**" in markdown
    assert (
        "Split into parts, as too long for one request: 2 contracts, in 5 parts,"
        " at most 3 in one." in markdown
    )
    assert "| Micro | 66.7 / 57.1 / 61.5 | 83.3 / 71.4 / 76.9 | +16.7 (" in markdown
    # The mean over the two fields that have any counts.
    assert "| Macro | 66.7 / 58.3 / 61.9 | 83.3 / 70.8 / 76.2 | +16.7 (" in markdown
    assert "| `governing_law` | 66.7 / 50.0 / 57.1 | 100.0 / 75.0 / 85.7 |" in markdown
    # A field whose scores are the same before and after has no line.
    assert "`non_compete`" not in markdown
    assert "Left out: the 40 of 41 fields that score the same" in markdown
    assert (
        "| Micro, only the contracts with a repair | 50.0 / 66.7 / 57.1 |" in markdown
    )
    assert "| needs review | 1 | 50.0 (" in markdown
    assert "| valid or repaired | 3 | 100.0 (" in markdown
    assert (
        "3 repairs answered, 1 by a call in this run and 2 from the cache" in markdown
    )
    assert "$0.0030 at list price, $0.60 per 1,000 contracts" in markdown
    assert "4.0 seconds for each call" in markdown


def test_a_run_without_repairs_shows_a_change_of_zero(tmp_path: Path) -> None:
    """Nothing was repaired and nothing found, and the section still says so."""
    names = ["a.pdf", "b.pdf"]
    counts: CountsByField = {"governing_law": (1, 0, 0), "non_compete": (1, 1, 0)}
    rows = score_rows(dict.fromkeys(names, counts))
    export_run(
        tmp_path,
        rows,
        rows,
        contract_results(dict.fromkeys(names, "valid")),
        [output(name, "first", False, 1.0) for name in names],
        [],
    )

    report = compute_validation(tmp_path)

    assert report.every_contract.first == report.every_contract.final
    zero = Interval(low=0.0, high=0.0, draws=1000)
    assert report.every_contract.change_intervals.micro.f1 == zero
    assert report.repaired_contracts is None
    assert report.needs_review is None
    assert report.repairs.answers == 0
    assert report.repairs.seconds_per_call is None
    markdown = "\n".join(validation_lines(report))
    assert "The checks found nothing." in markdown
    assert "**Straight-through rate: 100.0%**" in markdown
    assert "Every contract was sent whole, in one request." in markdown
    assert "Left out: the 41 of 41 fields that score the same" in markdown
    assert "No record needs review" in markdown
    assert "No repair was answered." in markdown


def group(contracts: int, low: float, high: float) -> Group:
    """Some contracts whose F1 is between the two, with made-up other scores."""
    f1 = Interval(low=low, high=high, draws=1000)
    return Group(
        contracts, Scores(0.5, 0.5, (low + high) / 2), ScoreIntervals(None, None, f1)
    )


OTHERS = group(contracts=80, low=0.80, high=0.86)


@pytest.mark.parametrize(
    ("needs_review", "others", "verdict"),
    [
        (group(12, 0.60, 0.79), OTHERS, "clearly worse than the others"),
        # The two intervals share 80.
        (group(12, 0.60, 0.80), OTHERS, "not clearly worse than the others"),
        (group(12, 0.85, 0.95), OTHERS, "the flag is not doing its job"),
        (group(9, 0.10, 0.20), OTHERS, "too few to tell"),
        (None, OTHERS, "No record needs review"),
        (group(12, 0.60, 0.79), None, "Every record needs review"),
    ],
)
def test_the_flag_does_its_job_when_the_records_it_marks_are_clearly_worse(
    needs_review: Group | None, others: Group | None, verdict: str
) -> None:
    """Clearly worse is an F1 whose whole interval is below that of the others."""
    assert verdict in describe_flag(needs_review, others)
