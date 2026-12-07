"""Merges the records of a contract's parts into one record of the whole contract."""

import json
from collections.abc import Sequence
from typing import Any

from docintel.domain.fields import ALL_FIELDS, FieldType
from docintel.domain.problems import Problem, Severity
from docintel.domain.record import (
    ClauseAnswer,
    ContractRecord,
    DateAnswer,
    DurationAnswer,
    ExpirationDateAnswer,
    PartiesAnswer,
    Quote,
    RecordPart,
    TextAnswer,
)
from docintel.evaluation.parties import same_party
from docintel.evaluation.scoring import is_same_value

LAYER = "merge"

# An answer that holds one value, or null.
type ValueAnswer = TextAnswer | DateAnswer | ExpirationDateAnswer | DurationAnswer


def merge_records(
    records: list[ContractRecord | None],
) -> tuple[ContractRecord | None, list[Problem]]:
    """Merges the parts' records, given in the parts' order.

    A part's record is None when its answer did not load into one.

    Returns:
        The merged record, or None when no part has one. An error for each part
        without a record, as its text went unread, and a warning for each field
        on which parts give different values.
    """
    problems = []
    loaded = []
    for number, record in enumerate(records, start=1):
        if record is None:
            message = f"Part {number} of {len(records)} gave no record."
            problems.append(Problem(LAYER, "part_without_record", None, message))
        else:
            loaded.append(record)
    if not loaded:
        return None, problems

    answers: dict[str, RecordPart] = {}
    for field in ALL_FIELDS:
        part_answers = [getattr(record, field.name) for record in loaded]
        if field.type == FieldType.CLAUSE:
            answers[field.name] = merge_clauses(part_answers)
        elif field.type == FieldType.ENTITY_LIST:
            answers[field.name] = merge_parties(part_answers)
        else:
            answer, different = merge_values(field.type, part_answers)
            answers[field.name] = answer
            if different:
                problems.append(disagreement(field.name, answer, different))
    return ContractRecord.model_validate(answers), problems


def merge_clauses(answers: list[ClauseAnswer]) -> ClauseAnswer:
    """Present when any part says so, with the quotes of every part that says so."""
    saying_present = []
    for answer in answers:
        if answer.present:
            saying_present.append(answer)
    if saying_present:
        return ClauseAnswer(evidence=quotes_of(saying_present), present=True)
    # Every part says absent; a quote can be what shows the absence.
    return ClauseAnswer(evidence=quotes_of(answers), present=False)


def merge_parties(answers: list[PartiesAnswer]) -> PartiesAnswer:
    """Every name any part gives, once for each party the scorer would count.

    The quotes are those of the parts that name any party.
    """
    names: list[str] = []
    naming = []
    for answer in answers:
        if answer.names:
            naming.append(answer)
        for name in answer.names:
            if not any(same_party(name, kept) for kept in names):
                names.append(name)
    if not naming:
        naming = answers
    return PartiesAnswer(evidence=quotes_of(naming), names=names)


def merge_values(
    field_type: FieldType, answers: list[ValueAnswer]
) -> tuple[ValueAnswer, list[ValueAnswer]]:
    """Keeps the earliest part's value; any value beats an empty answer.

    A contract states its terms early, and later parts repeat or amend them.

    Returns:
        The merged answer, with the quotes of every part giving the same value by
        the scorer's comparison, and the answers of the parts giving another.
    """
    answered = []
    for answer in answers:
        if answer.value is not None:
            answered.append(answer)
    if not answered:
        return answers[0].model_copy(update={"evidence": quotes_of(answers)}), []

    kept = answered[0]
    # Only answers with a value were kept above.
    assert kept.value is not None
    same = []
    different = []
    for answer in answered:
        if is_same_value(field_type, kept.value, answer.value):
            same.append(answer)
        else:
            different.append(answer)
    return kept.model_copy(update={"evidence": quotes_of(same)}), different


def quotes_of(
    answers: Sequence[ClauseAnswer | PartiesAnswer | ValueAnswer],
) -> list[Quote]:
    """Every quote of the answers, a text found twice kept once.

    The quotes are new, as the merged record's check writes its own page on each.
    """
    quotes = []
    texts = set()
    for answer in answers:
        for quote in answer.evidence:
            if quote.text not in texts:
                texts.add(quote.text)
                quotes.append(Quote(text=quote.text))
    return quotes


def disagreement(
    field_name: str, kept: ValueAnswer, different: list[ValueAnswer]
) -> Problem:
    """A warning that names the value kept and the values left out."""
    left_out = []
    for answer in different:
        left_out.append(written(answer))
    message = (
        f"The parts give different values. The earliest part's, {written(kept)}, is"
        f" kept; the others give {', '.join(left_out)}."
    )
    return Problem(LAYER, "parts_disagree", field_name, message, Severity.WARNING)


def written(answer: ValueAnswer) -> str:
    """Writes an answer's value as it is stored, such as "2019-01-07"."""
    return json.dumps(answer.model_dump(mode="json")["value"])


def merge_stored_records(
    records: list[dict[str, Any] | None],
) -> dict[str, Any] | None:
    """Merges records as stored, one for each part, None for a part without one.

    Gives a single part's record unchanged.
    """
    if len(records) == 1:
        return records[0]
    loaded: list[ContractRecord | None] = []
    for record in records:
        if record is None:
            loaded.append(None)
        else:
            loaded.append(ContractRecord.model_validate_json(json.dumps(record)))
    merged, _ = merge_records(loaded)
    if merged is None:
        return None
    return merged.model_dump(mode="json")
