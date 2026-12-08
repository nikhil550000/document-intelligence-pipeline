"""Tests for merged records compared with whole ones, worked out by hand."""

import copy
import csv
from collections import Counter
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from docintel.domain.fields import ALL_FIELDS, Field, FieldType
from docintel.domain.values import Duration, DurationUnit
from docintel.evaluation.agreement import (
    ADDS,
    AGREES,
    DIFFERS,
    MISSES,
    RunTotals,
    compare_answer,
    compare_records,
    write_agreement,
)
from docintel.evaluation.scoring import ModelAnswer

DOCUMENT_NAME = Field("document_name", FieldType.TEXT)
PARTIES = Field("parties", FieldType.ENTITY_LIST)
EFFECTIVE_DATE = Field("effective_date", FieldType.DATE)
RENEWAL_TERM = Field("renewal_term", FieldType.DURATION)
GOVERNING_LAW = Field("governing_law", FieldType.JURISDICTION)
EXCLUSIVITY = Field("exclusivity", FieldType.CLAUSE)


@pytest.mark.parametrize(
    ("field", "whole", "merged", "expected"),
    [
        # Capitals and punctuation go before names are compared.
        (DOCUMENT_NAME, "Supply Agreement", "SUPPLY AGREEMENT.", AGREES),
        (DOCUMENT_NAME, None, None, AGREES),
        (EFFECTIVE_DATE, date(2019, 1, 7), date(2019, 2, 1), DIFFERS),
        (RENEWAL_TERM, None, Duration(1, DurationUnit.YEARS), ADDS),
        (GOVERNING_LAW, "Nevada", None, MISSES),
        (GOVERNING_LAW, "Nevada", "Texas", DIFFERS),
        # Absent is no answer, so absent and nothing agree.
        (EXCLUSIVITY, False, None, AGREES),
        (EXCLUSIVITY, False, True, ADDS),
        (EXCLUSIVITY, True, False, MISSES),
        (EXCLUSIVITY, True, True, AGREES),
        (PARTIES, ["Acme Inc."], ["ACME, Inc."], AGREES),
        (PARTIES, ["Acme Inc."], ["Acme Inc.", "Beta LLC"], ADDS),
        (PARTIES, ["Acme Inc.", "Beta LLC"], ["Beta LLC"], MISSES),
        (PARTIES, ["Acme Inc."], ["Beta LLC"], DIFFERS),
        (PARTIES, [], [], AGREES),
        (PARTIES, None, ["Beta LLC"], ADDS),
    ],
)
def test_compare_answer(
    field: Field, whole: ModelAnswer, merged: ModelAnswer, expected: str
) -> None:
    """Each kind of answer, of each field type, stands as worked out by hand."""
    assert compare_answer(field, whole, merged) == expected


def test_compare_records_counts_every_field_of_every_contract(
    empty_record: dict[str, Any],
) -> None:
    """Two contracts give each field two counts, each of the kind worked out."""
    first_whole = copy.deepcopy(empty_record)
    first_whole["governing_law"]["value"] = "Nevada"
    first_whole["parties"]["names"] = ["Acme Inc."]
    first_merged = copy.deepcopy(empty_record)
    first_merged["governing_law"]["value"] = "Texas"
    first_merged["parties"]["names"] = ["Acme Inc.", "Beta LLC"]
    first_merged["exclusivity"]["present"] = True
    second_whole = copy.deepcopy(empty_record)
    second_whole["renewal_term"]["value"] = {"amount": 1, "unit": "years"}
    second_merged = copy.deepcopy(empty_record)

    counts = compare_records(
        [(first_whole, first_merged), (second_whole, second_merged)]
    )

    assert counts["governing_law"] == Counter({DIFFERS: 1, AGREES: 1})
    assert counts["parties"] == Counter({ADDS: 1, AGREES: 1})
    assert counts["exclusivity"] == Counter({ADDS: 1, AGREES: 1})
    assert counts["renewal_term"] == Counter({AGREES: 1, MISSES: 1})
    assert counts["document_name"] == Counter({AGREES: 2})
    for field in ALL_FIELDS:
        assert counts[field.name].total() == 2


def test_write_agreement_adds_up_by_type_and_by_field(tmp_path: Path) -> None:
    """The table by type, the warnings and the cost ratio come from the counts."""
    counts: dict[str, Counter[str]] = {}
    for field in ALL_FIELDS:
        counts[field.name] = Counter({AGREES: 3})
    counts["governing_law"] = Counter({AGREES: 1, DIFFERS: 2})
    counts["exclusivity"] = Counter({AGREES: 2, ADDS: 1})
    totals = [
        RunTotals("whole", 3, 3, 30_000, 3_000, Decimal("0.10")),
        RunTotals("split", 3, 12, 120_000, 12_000, Decimal("0.35")),
    ]

    write_agreement(tmp_path, "made up", counts, Counter({"governing_law": 2}), totals)

    markdown = (tmp_path / "agreement.md").read_text(encoding="utf-8")
    fields = len(ALL_FIELDS) * 3
    agreeing = fields - 3
    assert f"| all | {fields} | {agreeing} | 1 | 0 | 2 |" in markdown
    assert "| jurisdiction | 3 | 1 | 0 | 0 | 2 |" in markdown
    assert "| governing_law | 2 |" in markdown
    assert "3.50 times as much" in markdown
    with (tmp_path / "agreement.csv").open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == len(ALL_FIELDS)
    for row in rows:
        row_total = 0
        for kind in (AGREES, ADDS, MISSES, DIFFERS):
            row_total += int(row[kind])
        assert row_total == 3
    law = next(row for row in rows if row["field"] == "governing_law")
    assert law["parts_disagree"] == "2"
