"""Which contracts a reviewer opens to answer one question about clauses.

Worked out from a run's exported files, at no model cost: for a clause, the
model's yes or no and CUAD's are read back from the scores.
"""

import csv
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from pathlib import Path

import duckdb

from docintel.evaluation.intervals import (
    DRAWS,
    RESAMPLING_SEED,
    ScoreIntervals,
    draw_contracts,
    intervals_of_scores,
    report_intervals,
)
from docintel.evaluation.metrics import (
    Scores,
    add_counts,
    add_up_by_field,
    scores_from_counts,
    support,
)
from docintel.evaluation.report import (
    CONTRACTS_FILE,
    PROBLEMS_FILE,
    SCORES_FILE,
    TIMED_ANSWERS,
    counts_from_file,
    score_cells,
    table,
)
from docintel.evaluation.scoring import Counts, CountsByContract

# Which contracts have uncapped liability, a change-of-control clause or a non-compete?
QUESTION_FIELDS = ("uncapped_liability", "change_of_control", "non_compete")

# The last answer checked decides the status: a repair's errors over the first
# answer's, a merged record's over its parts'.
CHECK_ORDER = ("first", "repair", "merged")


class Group(Enum):
    """Where one contract ends up once the list is checked against CUAD."""

    FOUND = "found"
    EXTRA = "extra"
    MISSED = "missed"
    CLEARED = "cleared"
    # No record: the model never read it, so it is neither a yes nor a no.
    UNRESOLVED = "unresolved"


@dataclass(frozen=True)
class ContractAnswers:
    """One contract's status, and which of the question's clauses each side sees."""

    contract: str
    status: str
    model_yes: tuple[str, ...]
    cuad_yes: tuple[str, ...]
    # An error that decided the record's status puts its answers in doubt.
    flagged: bool


@dataclass(frozen=True)
class ListCheck:
    """One list of contracts, checked against CUAD."""

    groups: dict[Group, int]
    scores: Scores
    intervals: ScoreIntervals

    @property
    def to_open(self) -> int:
        """The contracts a reviewer opens: the list, and every one without a record."""
        return (
            self.groups[Group.FOUND]
            + self.groups[Group.EXTRA]
            + self.groups[Group.UNRESOLVED]
        )


@dataclass(frozen=True)
class FieldLine:
    """One of the question's fields, scored as the run's report scores it."""

    name: str
    counts: Counts
    scores: Scores
    intervals: ScoreIntervals


@dataclass(frozen=True)
class Shortlist:
    """The question answered from one run, with and without the flagged records."""

    run_name: str
    answers: list[ContractAnswers]
    without_review: ListCheck
    with_review: ListCheck
    fields: list[FieldLine]
    cost_usd: Decimal
    cached: int
    median_seconds: float | None


def make_shortlist(run_folder: Path) -> Shortlist:
    """Answers the question from a reported run's folder of result files."""
    counts_by_contract = counts_from_file(run_folder / SCORES_FILE)
    answers = read_answers(run_folder, counts_by_contract)
    counts_by_field = add_up_by_field(list(counts_by_contract.values()))
    intervals = report_intervals(counts_by_contract, RESAMPLING_SEED, DRAWS)
    fields = []
    for name in QUESTION_FIELDS:
        counts = counts_by_field[name]
        fields.append(
            FieldLine(
                name, counts, scores_from_counts(counts), intervals.by_field[name]
            )
        )

    with duckdb.connect() as database:
        row = database.execute(
            "SELECT sum(cost_usd), countif(from_cache),"
            f" median(total_seconds) {TIMED_ANSWERS} FROM read_parquet($path)",
            {"path": (run_folder / CONTRACTS_FILE).as_posix()},
        ).fetchone()
    assert row is not None
    cost_usd, cached, median_seconds = row

    return Shortlist(
        run_name=run_folder.name,
        answers=answers,
        without_review=check_list(answers, with_review=False),
        with_review=check_list(answers, with_review=True),
        fields=fields,
        cost_usd=cost_usd,
        cached=cached,
        median_seconds=median_seconds,
    )


def read_answers(
    run_folder: Path, counts_by_contract: CountsByContract
) -> list[ContractAnswers]:
    """Reads each contract's status, and its answers to the question from its counts."""
    with duckdb.connect() as database:
        statuses = database.execute(
            "SELECT contract, status FROM read_parquet($path) ORDER BY contract",
            {"path": (run_folder / CONTRACTS_FILE).as_posix()},
        ).fetchall()
        errors = []
        # A run exported before records were checked has no file of problems.
        if (run_folder / PROBLEMS_FILE).exists():
            errors = database.execute(
                "SELECT contract, output_kind, field_name FROM read_parquet($path)"
                " WHERE severity = 'error'",
                {"path": (run_folder / PROBLEMS_FILE).as_posix()},
            ).fetchall()
    flagged = flagged_contracts(errors)

    answers = []
    for contract, status in statuses:
        model_yes = []
        cuad_yes = []
        # A clause is never left out of scoring, so every contract has its counts.
        for name in QUESTION_FIELDS:
            counts = counts_by_contract[contract][name]
            if counts.true_positives + counts.false_positives > 0:
                model_yes.append(name)
            if counts.true_positives + counts.false_negatives > 0:
                cuad_yes.append(name)
        is_flagged = status == "needs_review" and contract in flagged
        answers.append(
            ContractAnswers(
                contract, status, tuple(model_yes), tuple(cuad_yes), is_flagged
            )
        )
    return answers


def flagged_contracts(errors: list[tuple[str, str, str | None]]) -> set[str]:
    """Finds the contracts whose deciding errors put the question's answers in doubt.

    An error names one of the question's fields, or no field at all (an answer
    that was not JSON, in which nothing can be trusted).

    Args:
        errors: The contract, the answer checked and the field of each error.
    """
    kinds_by_contract: dict[str, set[str]] = {}
    for contract, output_kind, _ in errors:
        kinds_by_contract.setdefault(contract, set()).add(output_kind)

    flagged = set()
    for contract, output_kind, field_name in errors:
        deciding_kind = max(kinds_by_contract[contract], key=CHECK_ORDER.index)
        if output_kind != deciding_kind:
            continue
        if field_name is None or field_name in QUESTION_FIELDS:
            flagged.add(contract)
    return flagged


def group_of(answers: ContractAnswers, with_review: bool) -> Group:
    """Says where a contract ends up, with or without the flagged records added."""
    if answers.status == "failed":
        return Group.UNRESOLVED
    on_list = len(answers.model_yes) > 0
    if with_review and answers.flagged:
        on_list = True
    in_cuad = len(answers.cuad_yes) > 0
    if on_list and in_cuad:
        return Group.FOUND
    if on_list:
        return Group.EXTRA
    if in_cuad:
        return Group.MISSED
    return Group.CLEARED


def check_list(answers: list[ContractAnswers], with_review: bool) -> ListCheck:
    """Counts each group, and the list's scores with their 95% intervals.

    A contract without a record that has a clause in CUAD counts as not found, as
    the client does not learn of that clause either.
    """
    groups = {group: 0 for group in Group}
    counts_by_contract = {}
    for contract_answers in answers:
        group = group_of(contract_answers, with_review)
        groups[group] += 1
        counts = Counts(0, 0, 0)
        if group == Group.FOUND:
            counts = Counts(1, 0, 0)
        elif group == Group.EXTRA:
            counts = Counts(0, 1, 0)
        elif len(contract_answers.cuad_yes) > 0:
            counts = Counts(0, 0, 1)
        counts_by_contract[contract_answers.contract] = counts

    scores = scores_from_counts(add_counts(list(counts_by_contract.values())))
    drawn_scores = []
    for contracts in draw_contracts(list(counts_by_contract), RESAMPLING_SEED, DRAWS):
        drawn_counts = [counts_by_contract[contract] for contract in contracts]
        drawn_scores.append(scores_from_counts(add_counts(drawn_counts)))
    return ListCheck(groups, scores, intervals_of_scores(drawn_scores))


def write_shortlist(folder: Path, title: str, shortlists: list[Shortlist]) -> None:
    """Writes each run's lists and fields' scores as Markdown, its contracts as CSV."""
    folder.mkdir(parents=True, exist_ok=True)
    list_header = [
        "Run",
        "List",
        "Found",
        "Extra",
        "Missed",
        "Cleared",
        "Unresolved",
        "To open",
        "Opened per contract found",
        "Precision",
        "Recall",
        "F1",
    ]
    list_rows = []
    field_rows = []
    run_lines = []
    for shortlist in shortlists:
        run = f"`{shortlist.run_name}`"
        list_rows.append(
            [run, *list_row("The model's answers", shortlist.without_review)]
        )
        list_rows.append(
            [run, *list_row("With flagged records added", shortlist.with_review)]
        )
        for field in shortlist.fields:
            cells = score_cells(field.scores, field.intervals)
            support_cell = str(support(field.counts))
            field_rows.append([run, f"`{field.name}`", *cells, support_cell])
        timing = (
            "No new answers to time."
            if shortlist.median_seconds is None
            else f"Median per fresh record was {shortlist.median_seconds:.2f} s."
        )
        run_lines.append(
            f"- {run} covered {len(shortlist.answers)} contracts"
            f" ({shortlist.cached} fully cached) for ${shortlist.cost_usd:.2f}."
            f" {timing}"
        )

    lines = [f"# {title}", ""]
    lines += run_lines
    lines += [
        "",
        "Costs include cached answers at list price. Times include parsing and exclude"
        " failures and fully cached records.",
        "",
    ]
    lines += table(list_header, list_rows)
    field_names = []
    for name in QUESTION_FIELDS:
        field_names.append(f"`{name}`")
    lines += [
        "",
        "A contract is on the list when the model says yes to any of"
        f" {', '.join(field_names)}, once however"
        " many. Found: CUAD has one of them too. Extra: CUAD has none. Missed: CUAD"
        " has one, the list leaves the contract out. Cleared: neither has one."
        " Unresolved: the contract failed, so the model said nothing; it is opened,"
        " and one with a clause in CUAD counts as not found. A flagged record is"
        " added when an error that decided its status names one of the three"
        " fields, or no field. Scores in percent, with their 95% interval from the"
        " contracts drawn again.",
        "",
    ]
    field_header = ["Run", "Field", "Precision", "Recall", "F1", "Support"]
    lines += table(field_header, field_rows)
    lines += [
        "",
        "Counted on each run's contracts only. On `dev` it is a development result,"
        " no claim about new contracts.",
    ]
    (folder / "shortlist.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    with (folder / "shortlist.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        header = ["run", "contract", "status", "flagged"]
        header += [f"model_{name}" for name in QUESTION_FIELDS]
        header += [f"cuad_{name}" for name in QUESTION_FIELDS]
        header += ["group", "group_with_review"]
        writer.writerow(header)
        for shortlist in shortlists:
            for answers in shortlist.answers:
                row: list[object] = [
                    shortlist.run_name,
                    answers.contract,
                    answers.status,
                    answers.flagged,
                ]
                row += [name in answers.model_yes for name in QUESTION_FIELDS]
                row += [name in answers.cuad_yes for name in QUESTION_FIELDS]
                row.append(group_of(answers, with_review=False).value)
                row.append(group_of(answers, with_review=True).value)
                writer.writerow(row)


def list_row(name: str, check: ListCheck) -> list[str]:
    """One line of the lists' table."""
    found = check.groups[Group.FOUND]
    per_found = "-"
    if found > 0:
        per_found = f"{check.to_open / found:.2f}"
    return [
        name,
        str(found),
        str(check.groups[Group.EXTRA]),
        str(check.groups[Group.MISSED]),
        str(check.groups[Group.CLEARED]),
        str(check.groups[Group.UNRESOLVED]),
        str(check.to_open),
        per_found,
        *score_cells(check.scores, check.intervals),
    ]
