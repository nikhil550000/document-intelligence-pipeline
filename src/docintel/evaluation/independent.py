"""Score ten independently labelled fields of an original contract record."""

from typing import Any

from docintel.domain.fields import ALL_FIELDS, Field, FieldType
from docintel.domain.record import checked_value
from docintel.evaluation.gold import GoldAnswer, NoAnswer
from docintel.evaluation.scoring import Counts, score_answer
from docintel.evaluation.stored_gold import answers_of_record, read_gold_row

FIELD_NAMES = (
    "parties",
    "agreement_date",
    "effective_date",
    "expiration_date",
    "governing_law",
    "renewal_term",
    "non_compete",
    "change_of_control",
    "cap_on_liability",
    "uncapped_liability",
)


def _reference(field: Field, label: dict[str, Any]) -> GoldAnswer | None:
    decisions = label.keys() & {"values", "absent", "ambiguous"}
    if decisions == {"ambiguous"}:
        reason = label["ambiguous"]
        if isinstance(reason, str) and reason.strip():
            return None
    if decisions == {"absent"} and label["absent"] is True:
        return NoAnswer()
    values = label.get("values")
    if decisions != {"values"} or not isinstance(values, list) or not values:
        raise ValueError(f"Expected one reference decision for {field.name}")

    # Parties form one list. Other fields accept any one of the listed values.
    if field.type == FieldType.ENTITY_LIST:
        checked_value(field.name, values)
    for value in values:
        if field.type != FieldType.ENTITY_LIST:
            checked_value(field.name, value)
        if value is None or value is False:
            raise ValueError(f"Expected a positive value for {field.name}")
        if isinstance(value, str) and not value.strip():
            raise ValueError(f"Empty reference text for {field.name}")
        if field.type == FieldType.DURATION and value["amount"] <= 0:
            raise ValueError(f"Expected a positive duration for {field.name}")
    return read_gold_row(field, "value", None, values)


def score_independent(
    labels: dict[str, dict[str, Any]], record: dict[str, Any] | None
) -> dict[str, Counts]:
    """Score a full record or a failure, omitting only explicitly ambiguous fields."""
    different = labels.keys() ^ set(FIELD_NAMES)
    if different:
        raise ValueError(f"Missing or unexpected fields: {sorted(different)}")

    answers = answers_of_record(record)
    counts = {}
    for field in ALL_FIELDS:
        if field.name not in labels:
            continue
        gold = _reference(field, labels[field.name])
        if gold is None:
            continue
        result = score_answer(field, gold, answers[field.name])
        assert result is not None
        counts[field.name] = result
    return counts
