"""Tests for the three-clause list, on six made-up contracts counted by hand."""

from decimal import Decimal
from pathlib import Path

from docintel.domain.fields import ALL_FIELDS
from docintel.evaluation.report import (
    PROBLEMS_FILE,
    ContractResult,
    ProblemRow,
    ScoreRow,
    export_run,
)
from docintel.evaluation.scoring import Counts
from docintel.evaluation.shortlist import (
    Group,
    flagged_contracts,
    group_of,
    make_shortlist,
    write_shortlist,
)

FOUND = (1, 0, 0)
EXTRA = (0, 1, 0)
MISSED = (0, 0, 1)

# Each contract's status, and the counts of the question's fields that are not 0.
CONTRACTS: dict[str, tuple[str, dict[str, tuple[int, int, int]]]] = {
    # Two clauses in both: the contract is found once.
    "a.pdf": ("valid", {"non_compete": FOUND, "change_of_control": FOUND}),
    "b.pdf": ("valid", {"uncapped_liability": MISSED}),
    "c.pdf": ("valid", {"uncapped_liability": EXTRA}),
    # Failed: the scorer counts its non-compete as missed, as nothing was answered.
    "d.pdf": ("failed", {"non_compete": MISSED}),
    "e.pdf": ("needs_review", {"change_of_control": MISSED}),
    "f.pdf": ("needs_review", {}),
}
PROBLEMS: list[ProblemRow] = [
    ("e.pdf", "first", "grounding", "quote_not_found", "change_of_control", "error"),
    ("f.pdf", "first", "grounding", "quote_not_found", "governing_law", "error"),
]


def write_run(folder: Path, *, cached: bool = False) -> Path:
    """Exports the six contracts as a run's result files."""
    scores: list[ScoreRow] = []
    results = []
    for contract, (status, counts_by_field) in CONTRACTS.items():
        for field in ALL_FIELDS:
            counts = counts_by_field.get(field.name, (0, 0, 0))
            scores.append((contract, field.name, *counts, None))
        results.append(
            ContractResult(
                contract=contract,
                status=status,
                answered=status != "failed",
                reason=None,
                parts=None if status == "failed" else 1,
                from_cache=cached and status != "failed",
                input_tokens=1000,
                cached_input_tokens=0,
                output_tokens=100,
                cost_usd=Decimal("0.002"),
                parse_seconds=0.1,
                total_seconds=float(len(results) + 1),
            )
        )
    export_run(folder, scores, scores, results, [], PROBLEMS)
    return folder


def test_each_contract_lands_in_its_group(tmp_path: Path) -> None:
    """E is missed by the model and found once its flagged record is added."""
    shortlist = make_shortlist(write_run(tmp_path / "run"))

    without_review = {}
    with_review = {}
    for answers in shortlist.answers:
        without_review[answers.contract] = group_of(answers, with_review=False)
        with_review[answers.contract] = group_of(answers, with_review=True)

    assert without_review == {
        "a.pdf": Group.FOUND,
        "b.pdf": Group.MISSED,
        "c.pdf": Group.EXTRA,
        "d.pdf": Group.UNRESOLVED,
        "e.pdf": Group.MISSED,
        "f.pdf": Group.CLEARED,
    }
    assert with_review == without_review | {"e.pdf": Group.FOUND}


def test_the_counts_match_the_hand_count(tmp_path: Path) -> None:
    """Without review A and C are opened, and D, which has no record: 3.

    Recall counts D's non-compete as not found: 1 of 4 contracts with a clause,
    then 2 of 4 once E is added.
    """
    shortlist = make_shortlist(write_run(tmp_path / "run"))
    without_review = shortlist.without_review
    with_review = shortlist.with_review

    assert without_review.groups == {
        Group.FOUND: 1,
        Group.EXTRA: 1,
        Group.MISSED: 2,
        Group.CLEARED: 1,
        Group.UNRESOLVED: 1,
    }
    assert without_review.to_open == 3
    assert without_review.scores.precision == 0.5
    assert without_review.scores.recall == 0.25

    assert with_review.groups == {
        Group.FOUND: 2,
        Group.EXTRA: 1,
        Group.MISSED: 1,
        Group.CLEARED: 1,
        Group.UNRESOLVED: 1,
    }
    assert with_review.to_open == 4
    assert with_review.scores.precision == 2 / 3
    assert with_review.scores.recall == 0.5


def test_the_fields_are_scored_as_the_report_scores_them(tmp_path: Path) -> None:
    """D's non-compete is a miss here, as in the run's report."""
    shortlist = make_shortlist(write_run(tmp_path / "run"))

    counts = {}
    for field in shortlist.fields:
        counts[field.name] = field.counts
    assert counts == {
        "uncapped_liability": Counts(0, 1, 1),
        "change_of_control": Counts(1, 0, 1),
        "non_compete": Counts(1, 0, 1),
    }
    assert shortlist.cost_usd == Decimal("0.012")
    assert shortlist.median_seconds == 3.0  # 1, 2, 3, 5, 6. The fourth failed.


def test_cached_answers_and_failures_have_no_model_timing(tmp_path: Path) -> None:
    """An all-cache run must not display a model speed."""
    shortlist = make_shortlist(write_run(tmp_path / "run", cached=True))
    assert shortlist.median_seconds is None
    write_shortlist(tmp_path, "Cached", [shortlist])
    report = (tmp_path / "shortlist.md").read_text(encoding="utf-8")
    assert "5 fully cached" in report
    assert "No new answers to time" in report


def test_only_the_deciding_answers_errors_flag_a_record() -> None:
    """A repair's errors decide over the first answer's, a merged record's over both."""
    errors: list[tuple[str, str, str | None]] = [
        # Fixed by the repair, which failed on another field.
        ("repaired.pdf", "first", "non_compete"),
        ("repaired.pdf", "repair", "governing_law"),
        # The repair failed on one of the question's fields.
        ("still.pdf", "first", "governing_law"),
        ("still.pdf", "repair", "uncapped_liability"),
        # The merged record of the parts is checked last.
        ("parts.pdf", "repair", "governing_law"),
        ("parts.pdf", "merged", "change_of_control"),
        # An answer that was not JSON names no field.
        ("broken.pdf", "first", None),
    ]

    assert flagged_contracts(errors) == {"still.pdf", "parts.pdf", "broken.pdf"}


def test_a_run_exported_before_checks_has_no_flagged_record(tmp_path: Path) -> None:
    """Without a file of problems, the two lists are the same."""
    folder = write_run(tmp_path / "run")
    (folder / PROBLEMS_FILE).unlink()

    shortlist = make_shortlist(folder)

    assert shortlist.with_review.groups == shortlist.without_review.groups


def test_the_files_show_both_lists_and_every_contract(tmp_path: Path) -> None:
    """The table holds both lists; the CSV one line per contract with its groups."""
    shortlist = make_shortlist(write_run(tmp_path / "run"))
    folder = tmp_path / "out"

    write_shortlist(folder, "Made-up run", [shortlist])

    markdown = (folder / "shortlist.md").read_text(encoding="utf-8")
    assert "| `run` | The model's answers | 1 | 1 | 2 | 1 | 1 | 3 | 3.00 |" in markdown
    assert "| `run` | With flagged records added | 2 | 1 | 1 | 1 | 1 | 4 |" in markdown
    lines = (folder / "shortlist.csv").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 7
    assert lines[5] == (
        "run,e.pdf,needs_review,True,False,False,False,False,True,False,missed,found"
    )


def test_several_runs_share_one_table(tmp_path: Path) -> None:
    """Each run has its two lines and its three fields, in the order given."""
    first = make_shortlist(write_run(tmp_path / "first"))
    second = make_shortlist(write_run(tmp_path / "second"))
    folder = tmp_path / "out"

    write_shortlist(folder, "Two made-up runs", [first, second])

    markdown = (folder / "shortlist.md").read_text(encoding="utf-8")
    first_line = markdown.index("| `first` | The model's answers |")
    second_line = markdown.index("| `second` | The model's answers |")
    assert first_line < second_line
    assert markdown.count("| `second` | `") == 3
    lines = (folder / "shortlist.csv").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 13
