"""Compares the records merged from parts with the records of the whole contracts."""

import csv
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any

from docintel.domain.fields import ALL_FIELDS, Field, FieldType
from docintel.evaluation.report import table
from docintel.evaluation.scoring import ModelAnswer, is_same_value, score_party_names
from docintel.evaluation.stored_gold import answers_of_record

AGREES = "agrees"
ADDS = "adds"
MISSES = "misses"
DIFFERS = "differs"
KINDS = (AGREES, ADDS, MISSES, DIFFERS)


@dataclass(frozen=True)
class RunTotals:
    """What one run took for the contracts compared."""

    name: str
    contracts: int
    # The requests sent: one for each part, cached or not.
    parts: int
    input_tokens: int
    output_tokens: int
    # At list price, for every answer, cached or not.
    cost_usd: Decimal


def compare_answer(field: Field, whole: ModelAnswer, merged: ModelAnswer) -> str:
    """Says how the merged record's answer for a field stands against the whole's.

    The two are the same when the scorer would count them the same.
    """
    if field.type == FieldType.ENTITY_LIST:
        whole_names: list[str] = []
        if isinstance(whole, list):
            whole_names = whole
        counts = score_party_names(tuple(whole_names), merged)
        if counts.false_positives and counts.false_negatives:
            return DIFFERS
        if counts.false_positives:
            return ADDS
        if counts.false_negatives:
            return MISSES
        return AGREES

    if field.type == FieldType.CLAUSE:
        # Absent means no clause was found, as the scorer reads it.
        if whole is False:
            whole = None
        if merged is False:
            merged = None
    if whole is None and merged is None:
        return AGREES
    if whole is None:
        return ADDS
    if merged is None:
        return MISSES
    # Only the parties are a list, and they were compared above.
    assert not isinstance(whole, list)
    if is_same_value(field.type, whole, merged):
        return AGREES
    return DIFFERS


def compare_records(
    pairs: list[tuple[dict[str, Any], dict[str, Any]]],
) -> dict[str, Counter[str]]:
    """Counts, for each field, how the merged answers stand against the whole's.

    Args:
        pairs: For each contract, its whole-contract record and its merged one.
    """
    counts: dict[str, Counter[str]] = {}
    for field in ALL_FIELDS:
        counts[field.name] = Counter()
    for whole_record, merged_record in pairs:
        whole_answers = answers_of_record(whole_record)
        merged_answers = answers_of_record(merged_record)
        for field in ALL_FIELDS:
            kind = compare_answer(
                field, whole_answers[field.name], merged_answers[field.name]
            )
            counts[field.name][kind] += 1
    return counts


def write_agreement(
    folder: Path,
    title: str,
    counts: dict[str, Counter[str]],
    warnings: Counter[str],
    totals: list[RunTotals],
) -> None:
    """Writes the agreement table, the parts' disagreements and the costs.

    Args:
        folder: Where agreement.md and agreement.csv go.
        title: The Markdown file's title.
        counts: For each field, how the merged answers stand, from `compare_records`.
        warnings: For each field, how many contracts' parts gave different values.
        totals: The whole-contract run's, then the split run's.
    """
    folder.mkdir(parents=True, exist_ok=True)
    whole = totals[0]
    split = totals[1]
    by_type: dict[FieldType, Counter[str]] = {}
    for field_type in FieldType:
        by_type[field_type] = Counter()
    for field in ALL_FIELDS:
        by_type[field.type].update(counts[field.name])
    all_fields: Counter[str] = Counter()
    for type_counts in by_type.values():
        all_fields.update(type_counts)

    rows = []
    for field_type, type_counts in by_type.items():
        rows.append(count_cells(field_type.value, type_counts))
    rows.append(count_cells("all", all_fields))
    lines = [f"# {title}", ""]
    lines.append(
        f"The merged records of `{split.name}` against the records of the whole"
        f" contracts in `{whole.name}`, for the {split.contracts} contracts both"
        " answered, field by field. Agrees: the same answer by the scorer's"
        " comparison, or both empty. Adds: only the merged record answers. Misses:"
        " only the whole contract's record answers. Differs: both answer, not the"
        " same; for the parties, names both added and missed. A clause found absent"
        " counts as empty, as in the scorer."
    )
    lines.append("")
    lines += table(["Field type", "Fields", *KINDS], rows)

    lines += ["", "## Parts that disagree", ""]
    lines.append(
        f"Fields on which a contract's parts gave different values, the earliest"
        f" part's kept: {warnings.total()} in all."
    )
    if warnings:
        lines.append("")
        warning_rows = []
        for field_name, count in warnings.most_common():
            warning_rows.append([field_name, str(count)])
        lines += table(["Field", "Contracts"], warning_rows)

    lines += ["", "## Cost", ""]
    cost_rows = []
    for run in totals:
        cost_rows.append(
            [
                f"`{run.name}`",
                str(run.contracts),
                str(run.parts),
                f"{run.input_tokens:,}",
                f"{run.output_tokens:,}",
                f"${run.cost_usd:.2f}",
            ]
        )
    header = ["Run", "Contracts", "Requests", "Tokens in", "Tokens out", "Cost"]
    lines += table(header, cost_rows)
    lines.append("")
    lines.append(
        f"At list price, cached answers counted too. In parts, these contracts cost"
        f" {split.cost_usd / whole.cost_usd:.2f} times as much: the prompt is sent"
        " with every part, and every part gives a whole record."
    )
    (folder / "agreement.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    with (folder / "agreement.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["field", "field_type", *KINDS, "parts_disagree"])
        for field in ALL_FIELDS:
            field_counts = []
            for kind in KINDS:
                field_counts.append(counts[field.name][kind])
            writer.writerow(
                [field.name, field.type.value, *field_counts, warnings[field.name]]
            )


def count_cells(name: str, kind_counts: Counter[str]) -> list[str]:
    """Writes one line of the agreement table: the fields, then each kind's count."""
    cells = [name, str(kind_counts.total())]
    for kind in KINDS:
        cells.append(str(kind_counts[kind]))
    return cells
