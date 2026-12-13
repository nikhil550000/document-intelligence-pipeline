"""The record extracted from one contract: an answer and its quotes for each field."""

import json
from datetime import date
from typing import Any

from pydantic import BaseModel, ConfigDict
from pydantic.json_schema import SkipJsonSchema

from docintel.domain.values import Duration, Perpetual

# Raised whenever a field is added, removed or changes its shape, so that a
# stored record says which shape it has.
SCHEMA_VERSION = "2"


class RecordPart(BaseModel):
    """Refuses unknown keys, and values of the wrong type instead of converting them."""

    # Without strict, "yes" would be read as true and "30" as the number 30.
    model_config = ConfigDict(extra="forbid", strict=True)


class Quote(RecordPart):
    """A passage copied word for word from the contract."""

    text: str
    # The page it starts on, written by the grounding check: none when it was not
    # found. Left out of the schema, so the model is never asked for it.
    page: SkipJsonSchema[int | None] = None


# In every answer the quotes come first, so the model writes the passage before
# the answer it supports.


class TextAnswer(RecordPart):
    """A name written in the contract, or null when it gives none."""

    evidence: list[Quote]
    value: str | None


class PartiesAnswer(RecordPart):
    """The names of the parties who signed the contract."""

    evidence: list[Quote]
    names: list[str]


class DateAnswer(RecordPart):
    """A whole date, or null when the contract gives none."""

    evidence: list[Quote]
    value: date | None


class ExpirationDateAnswer(RecordPart):
    """The end of the initial term: a date, perpetual, or null."""

    evidence: list[Quote]
    value: date | Perpetual | None


class DurationAnswer(RecordPart):
    """A length of time, or null when the contract gives none."""

    evidence: list[Quote]
    value: Duration | None


class ClauseAnswer(RecordPart):
    """Whether the contract has a clause of this kind."""

    evidence: list[Quote]
    present: bool


class ContractRecord(RecordPart):
    """Every field of one contract. All are required, so none can be forgotten."""

    document_name: TextAnswer
    parties: PartiesAnswer
    agreement_date: DateAnswer
    effective_date: DateAnswer
    expiration_date: ExpirationDateAnswer
    renewal_term: DurationAnswer
    notice_to_terminate_renewal: DurationAnswer
    governing_law: TextAnswer
    most_favored_nation: ClauseAnswer
    competitive_restriction_exception: ClauseAnswer
    non_compete: ClauseAnswer
    exclusivity: ClauseAnswer
    no_solicit_of_customers: ClauseAnswer
    no_solicit_of_employees: ClauseAnswer
    non_disparagement: ClauseAnswer
    termination_for_convenience: ClauseAnswer
    right_of_first_refusal_offer_or_negotiation: ClauseAnswer
    change_of_control: ClauseAnswer
    anti_assignment: ClauseAnswer
    revenue_or_profit_sharing: ClauseAnswer
    price_restrictions: ClauseAnswer
    minimum_commitment: ClauseAnswer
    volume_restriction: ClauseAnswer
    ip_ownership_assignment: ClauseAnswer
    joint_ip_ownership: ClauseAnswer
    license_grant: ClauseAnswer
    non_transferable_license: ClauseAnswer
    affiliate_license_licensor: ClauseAnswer
    affiliate_license_licensee: ClauseAnswer
    unlimited_license: ClauseAnswer
    irrevocable_or_perpetual_license: ClauseAnswer
    source_code_escrow: ClauseAnswer
    post_termination_services: ClauseAnswer
    audit_rights: ClauseAnswer
    uncapped_liability: ClauseAnswer
    cap_on_liability: ClauseAnswer
    liquidated_damages: ClauseAnswer
    warranty_duration: ClauseAnswer
    insurance: ClauseAnswer
    covenant_not_to_sue: ClauseAnswer
    third_party_beneficiary: ClauseAnswer


def answer_key(field_name: str) -> str:
    """Names the key that holds a field's answer: present, names or value."""
    answer_type = ContractRecord.model_fields[field_name].annotation
    assert answer_type is not None
    # Every answer type has its quotes and one key more.
    keys: list[str] = list(answer_type.model_fields)
    keys.remove("evidence")
    return keys[0]


def checked_value(field_name: str, value: Any) -> Any:
    """Checks a value for one field as a record's own answer is checked.

    Returns:
        The value as a record holds it in JSON, such as "2024-01-31" for a date.

    Raises:
        pydantic.ValidationError: The value is not of the field's type.
    """
    answer_type = ContractRecord.model_fields[field_name].annotation
    assert answer_type is not None
    key = answer_key(field_name)
    # From JSON, as the model's answer is read: a date is a string there.
    answer = answer_type.model_validate_json(json.dumps({"evidence": [], key: value}))
    return answer.model_dump(mode="json")[key]
