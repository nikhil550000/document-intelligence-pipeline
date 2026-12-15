"""Offline checks for scoring independently labelled contracts."""

from typing import Any

import pytest

from docintel.evaluation.independent import score_independent
from docintel.evaluation.metrics import add_counts, scores_from_counts
from docintel.evaluation.scoring import Counts


@pytest.fixture
def labels() -> dict[str, Any]:
    """Two parties, two acceptable jurisdictions and one unresolved clause."""
    return {
        "parties": {"values": ["Amber Ltd", "Birch Inc."]},
        "agreement_date": {"values": ["2024-02-01"]},
        "effective_date": {"values": ["2024-03-01"]},
        "expiration_date": {"values": ["2025-02-28"]},
        "governing_law": {"values": ["New York", "Delaware"]},
        "renewal_term": {"values": [{"amount": 1, "unit": "years"}]},
        "non_compete": {"absent": True},
        "change_of_control": {"ambiguous": "A referenced schedule is missing."},
        "cap_on_liability": {"values": [True]},
        "uncapped_liability": {"values": [True]},
    }


def test_matching_answers_use_existing_comparisons(
    labels: dict[str, Any], empty_record: dict[str, Any]
) -> None:
    """Score a full record, including normalized values and unselected fields."""
    record = empty_record
    record["parties"]["names"] = ["Birch Inc", "The Amber Ltd"]
    record["agreement_date"]["value"] = "2024-02-01"
    record["effective_date"]["value"] = "2024-03-01"
    record["expiration_date"]["value"] = "2025-02-28"
    record["governing_law"]["value"] = "State of Delaware"
    record["renewal_term"]["value"] = {"amount": 12, "unit": "months"}
    record["cap_on_liability"]["present"] = True
    record["uncapped_liability"]["present"] = True
    record["change_of_control"]["present"] = True
    record["exclusivity"]["present"] = True

    counts = score_independent(labels, record)
    assert counts == score_independent(labels, record)
    assert set(counts) == set(labels) - {"change_of_control"}
    assert counts["parties"] == Counts(2, 0, 0)
    assert counts["non_compete"] == Counts(0, 0, 0)
    total = add_counts(list(counts.values()))
    assert total == Counts(9, 0, 0)
    assert scores_from_counts(total).f1 == 1


def test_wrong_values_and_extra_clause(
    labels: dict[str, Any], empty_record: dict[str, Any]
) -> None:
    """A wrong date costs both a miss and an extra. Parties count separately."""
    empty_record["agreement_date"]["value"] = "2024-03-01"
    empty_record["parties"]["names"] = ["Amber Ltd", "Cedar Ltd"]
    empty_record["non_compete"]["present"] = True
    counts = score_independent(labels, empty_record)
    assert counts["agreement_date"] == Counts(0, 1, 1)
    assert counts["parties"] == Counts(1, 1, 1)
    assert counts["non_compete"] == Counts(0, 1, 0)
    assert counts["cap_on_liability"] == Counts(0, 0, 1)


def test_empty_and_failed_records_miss_every_positive(
    labels: dict[str, Any], empty_record: dict[str, Any]
) -> None:
    """Neither failure nor an all-negative record earns a match."""
    counts = score_independent(labels, empty_record)
    assert counts == score_independent(labels, None)
    assert add_counts(list(counts.values())) == Counts(0, 0, 9)


@pytest.mark.parametrize(
    "label",
    [
        {},
        {"absent": False},
        {"ambiguous": " "},
        {"values": []},
        {"values": [False]},
        {"values": ["yes"]},
        {"values": [True], "absent": True},
    ],
)
def test_invalid_label_is_not_a_negative(
    labels: dict[str, Any], label: dict[str, Any]
) -> None:
    """Require one explicit decision and a correctly typed positive."""
    labels["non_compete"] = label
    with pytest.raises(ValueError):
        score_independent(labels, None)


def test_missing_field_is_not_an_absence(labels: dict[str, Any]) -> None:
    """A typo cannot silently change the fields scored."""
    labels["law"] = labels.pop("governing_law")
    with pytest.raises(ValueError, match="governing_law"):
        score_independent(labels, None)


@pytest.mark.parametrize(
    ("field", "values"),
    [
        ("parties", ["Amber Ltd", " "]),
        ("agreement_date", [None]),
        ("effective_date", ["perpetual"]),
        ("renewal_term", [{"amount": 0, "unit": "months"}]),
    ],
)
def test_unusable_reference_values_are_rejected(
    labels: dict[str, Any], field: str, values: list[Any]
) -> None:
    """An unusable positive would penalize every prediction."""
    labels[field] = {"values": values}
    with pytest.raises(ValueError):
        score_independent(labels, None)
