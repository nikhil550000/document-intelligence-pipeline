"""Tests for the request and the prompt it carries."""

import json

from docintel.domain.fields import ALL_FIELDS
from docintel.domain.record import ContractRecord
from docintel.extraction.request import (
    ModelSettings,
    build_repair_request,
    build_request,
    read_prompt,
    request_sha256,
)

SETTINGS = ModelSettings(model="m", max_tokens=1000, reasoning_effort="none")


def test_the_prompt_defines_every_field_once() -> None:
    """Each field has one line of definition, so none is left to guessing."""
    prompt = read_prompt(1)

    for field in ALL_FIELDS:
        assert prompt.count(f"- `{field.name}`: ") == 1


def test_the_prompt_ends_with_the_schema_of_the_record() -> None:
    """The model reads the schema too, as the provider advises."""
    prompt = read_prompt(1)

    schema_text = prompt.split("# The schema\n\n")[1]
    assert json.loads(schema_text) == ContractRecord.model_json_schema()


def test_the_same_request_has_the_same_key_and_any_change_a_new_one() -> None:
    """A cached answer is used only for exactly the request that got it."""
    first = request_sha256(build_request(SETTINGS, 1, ("A contract.",)))

    assert request_sha256(build_request(SETTINGS, 1, ("A contract.",))) == first
    assert request_sha256(build_request(SETTINGS, 1, ("A contract!",))) != first
    other_settings = ModelSettings(model="m", max_tokens=999, reasoning_effort="none")
    assert request_sha256(build_request(other_settings, 1, ("A contract.",))) != first


def test_the_request_is_the_one_the_stored_answers_were_given_to() -> None:
    """Any change to the prompt or the schema would pay for every answer again."""
    request = build_request(SETTINGS, 1, ("A contract.",))

    assert request_sha256(request) == (
        "297d116bb6e60c566c8bcee4b1b34e6942e821d68dc4089f5d7765c7fac8995d"
    )


def test_a_repair_request_continues_the_conversation_and_changes_nothing_else() -> None:
    """What the provider has already read stays in front, so it can be reused."""
    first = build_request(SETTINGS, 1, ("A contract.",))

    repair = build_repair_request(first, "The answer.", 1, "- The $5 error.")

    assert repair["messages"][:2] == first["messages"]
    assert repair["messages"][2] == {"role": "assistant", "content": "The answer."}
    assert "\n- The $5 error.\n" in repair["messages"][3]["content"]
    assert len(repair["messages"]) == 4
    without_messages = {**repair, "messages": first["messages"]}
    assert without_messages == first
