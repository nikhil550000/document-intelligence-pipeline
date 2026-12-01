"""Tests for the rules across the answers of a record."""

import json
from typing import Any

import pytest

from docintel.domain.problems import Severity
from docintel.domain.record import ContractRecord
from docintel.validation.consistency import check_consistency

QUOTE = [{"text": "a passage of the contract"}]


@pytest.fixture
def record(empty_record: dict[str, Any]) -> dict[str, Any]:
    """A record that breaks no rule: two parties, named in a quote, and nothing else."""
    empty_record["parties"] = {"evidence": QUOTE, "names": ["Alpha Inc.", "Beta LLC"]}
    return empty_record


def rules_broken(record: dict[str, Any]) -> list[tuple[str, str | None, Severity]]:
    """The rule, the field and the severity of each problem found in the record."""
    read = ContractRecord.model_validate_json(json.dumps(record))
    broken = []
    for problem in check_consistency(read):
        assert problem.layer == "consistency"
        broken.append((problem.rule, problem.field, problem.severity))
    return broken


def test_a_record_whose_answers_agree_has_no_problem(record: dict[str, Any]) -> None:
    """The record the other tests change breaks no rule by itself."""
    assert rules_broken(record) == []


def test_a_clause_marked_present_needs_a_quote(record: dict[str, Any]) -> None:
    """A reviewer could not find a clause that nothing points to."""
    record["non_compete"] = {"evidence": [], "present": True}
    assert rules_broken(record) == [
        ("clause_without_quote", "non_compete", Severity.ERROR)
    ]

    record["non_compete"] = {"evidence": QUOTE, "present": True}
    assert rules_broken(record) == []


def test_a_clause_marked_absent_may_have_a_quote(record: dict[str, Any]) -> None:
    """The quote can be what shows that the clause is absent."""
    record["third_party_beneficiary"] = {"evidence": QUOTE, "present": False}

    assert rules_broken(record) == []


@pytest.mark.parametrize(
    ("field_name", "answer"),
    [
        ("document_name", {"value": "Supply Agreement"}),
        ("parties", {"names": ["Alpha Inc.", "Beta LLC"]}),
        ("agreement_date", {"value": "2014-05-08"}),
        ("expiration_date", {"value": "perpetual"}),
        ("renewal_term", {"value": {"amount": 1, "unit": "years"}}),
        ("governing_law", {"value": "Nevada"}),
    ],
)
def test_an_answer_of_every_other_type_needs_a_quote(
    record: dict[str, Any], field_name: str, answer: dict[str, Any]
) -> None:
    """Names, dates, perpetual, durations and places are all held to it."""
    record[field_name] = {"evidence": [], **answer}
    assert rules_broken(record) == [("value_without_quote", field_name, Severity.ERROR)]

    record[field_name] = {"evidence": QUOTE, **answer}
    assert rules_broken(record) == []


def test_a_null_answer_may_have_a_quote(record: dict[str, Any]) -> None:
    """The contract speaks of it, but gives no value the field can hold."""
    record["expiration_date"] = {"evidence": QUOTE, "value": None}

    assert rules_broken(record) == []


@pytest.mark.parametrize(
    "field_name", ["agreement_date", "effective_date", "expiration_date"]
)
def test_a_date_must_be_from_1980_to_2100(
    record: dict[str, Any], field_name: str
) -> None:
    """Both years are inside the range, and the years next to them are not."""
    for value in ["1980-01-01", "2100-12-31"]:
        record[field_name] = {"evidence": QUOTE, "value": value}
        assert rules_broken(record) == []
    for value in ["1979-12-31", "2101-01-01"]:
        record[field_name] = {"evidence": QUOTE, "value": value}
        assert rules_broken(record) == [
            ("date_out_of_range", field_name, Severity.ERROR)
        ]


def test_a_contract_cannot_expire_before_it_is_effective(
    record: dict[str, Any],
) -> None:
    """The same day is allowed, and a contract with no end cannot break the rule."""
    record["effective_date"] = {"evidence": QUOTE, "value": "2014-05-08"}
    record["expiration_date"] = {"evidence": QUOTE, "value": "2014-05-07"}
    assert rules_broken(record) == [
        ("effective_after_expiration", "effective_date", Severity.ERROR)
    ]

    for value in ["2014-05-08", "perpetual", None]:
        record["expiration_date"] = {"evidence": QUOTE, "value": value}
        assert rules_broken(record) == []


def test_a_notice_period_without_a_renewal_term_is_a_warning(
    record: dict[str, Any],
) -> None:
    """It is unusual, but a contract can say it."""
    thirty_days = {"evidence": QUOTE, "value": {"amount": 30, "unit": "days"}}
    record["notice_to_terminate_renewal"] = thirty_days
    assert rules_broken(record) == [
        ("notice_without_renewal", "notice_to_terminate_renewal", Severity.WARNING)
    ]

    record["renewal_term"] = thirty_days
    assert rules_broken(record) == []


@pytest.mark.parametrize("names", [[], ["Alpha Inc."]])
def test_fewer_than_two_parties_is_a_warning(
    record: dict[str, Any], names: list[str]
) -> None:
    """A promise made by one company alone is still a contract."""
    record["parties"] = {"evidence": QUOTE, "names": names}

    assert rules_broken(record) == [
        ("fewer_than_two_parties", "parties", Severity.WARNING)
    ]
