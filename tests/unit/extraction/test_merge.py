"""Tests for merging the records of a contract's parts, worked out by hand."""

import json
from collections.abc import Callable
from datetime import date
from typing import Any

import pytest

from docintel.domain.problems import Problem, Severity
from docintel.domain.record import ContractRecord
from docintel.domain.values import Duration, DurationUnit, Perpetual
from docintel.extraction.merge import merge_records, merge_stored_records

type MakeRecord = Callable[..., ContractRecord]


@pytest.fixture
def record(empty_record: dict[str, Any]) -> MakeRecord:
    """Makes a part's record: empty, but for the answers given by field name."""

    def make(**answers: dict[str, Any]) -> ContractRecord:
        return ContractRecord.model_validate_json(json.dumps(empty_record | answers))

    return make


def quotes(*texts: str) -> list[dict[str, str]]:
    """Quotes as the model writes them."""
    return [{"text": text} for text in texts]


def quote_texts(answer: Any) -> list[str]:
    """The texts of an answer's quotes, in order."""
    return [quote.text for quote in answer.evidence]


def test_a_clause_is_present_when_any_part_says_so(record: MakeRecord) -> None:
    """Part 1 says absent; parts 2 and 3 say present, and quote the same line once."""
    absent = {"evidence": [], "present": False}
    present = {"evidence": quotes("A shall not compete."), "present": True}
    present_twice = {
        "evidence": quotes("A shall not compete.", "B shall not compete."),
        "present": True,
    }

    merged, problems = merge_records(
        [
            record(non_compete=absent),
            record(non_compete=present),
            record(non_compete=present_twice),
        ]
    )

    assert merged is not None
    assert merged.non_compete.present is True
    assert quote_texts(merged.non_compete) == [
        "A shall not compete.",
        "B shall not compete.",
    ]
    assert problems == []


def test_a_clause_absent_in_every_part_keeps_the_quotes_that_show_it(
    record: MakeRecord,
) -> None:
    """A quote given with an absent clause is kept, from whichever part gave it."""
    shown = {"evidence": quotes("No party has an exclusive right."), "present": False}
    silent = {"evidence": [], "present": False}

    merged, _ = merge_records([record(exclusivity=silent), record(exclusivity=shown)])

    assert merged is not None
    assert merged.exclusivity.present is False
    assert quote_texts(merged.exclusivity) == ["No party has an exclusive right."]


def test_the_parties_are_every_name_given_each_party_once(record: MakeRecord) -> None:
    """`The Acme Inc` is `Acme Inc.` to the scorer, so it is counted once.

    Part 3 names no party, so it adds no quote.
    """
    first = {
        "evidence": quotes("between Acme Inc. and Beta LLC"),
        "names": ["Acme Inc.", "Beta LLC"],
    }
    second = {
        "evidence": quotes("The Acme Inc", "Gamma Corp, as guarantor"),
        "names": ["The Acme Inc", "Gamma Corp"],
    }
    third = {"evidence": quotes("the parties above"), "names": []}

    merged, problems = merge_records(
        [record(parties=first), record(parties=second), record(parties=third)]
    )

    assert merged is not None
    assert merged.parties.names == ["Acme Inc.", "Beta LLC", "Gamma Corp"]
    assert quote_texts(merged.parties) == [
        "between Acme Inc. and Beta LLC",
        "The Acme Inc",
        "Gamma Corp, as guarantor",
    ]
    assert problems == []


def test_a_value_beats_an_empty_answer_and_parts_that_agree_add_their_quotes(
    record: MakeRecord,
) -> None:
    """Part 1 gives no date; parts 2 and 3 give the same one, each with a quote."""
    empty = {"evidence": [], "value": None}
    second = {
        "evidence": quotes("effective as of January 7, 2019"),
        "value": "2019-01-07",
    }
    third = {"evidence": quotes("dated 7 January 2019"), "value": "2019-01-07"}

    merged, problems = merge_records(
        [
            record(effective_date=empty),
            record(effective_date=second),
            record(effective_date=third),
        ]
    )

    assert merged is not None
    assert merged.effective_date.value == date(2019, 1, 7)
    assert quote_texts(merged.effective_date) == [
        "effective as of January 7, 2019",
        "dated 7 January 2019",
    ]
    assert problems == []


def test_values_are_the_same_by_the_scorers_comparison(record: MakeRecord) -> None:
    """Twelve months is one year, and `State of Delaware` is `Delaware`."""
    months = {
        "evidence": quotes("renews for twelve months"),
        "value": {"amount": 12, "unit": "months"},
    }
    year = {
        "evidence": quotes("renews for one year"),
        "value": {"amount": 1, "unit": "years"},
    }
    delaware = {"evidence": quotes("laws of Delaware"), "value": "Delaware"}
    state = {"evidence": quotes("State of Delaware"), "value": "State of Delaware"}

    merged, problems = merge_records(
        [
            record(renewal_term=months, governing_law=delaware),
            record(renewal_term=year, governing_law=state),
        ]
    )

    assert merged is not None
    assert merged.renewal_term.value == Duration(amount=12, unit=DurationUnit.MONTHS)
    assert merged.governing_law.value == "Delaware"
    assert len(merged.renewal_term.evidence) == 2
    assert len(merged.governing_law.evidence) == 2
    assert problems == []


def test_when_parts_disagree_the_earliest_value_is_kept_with_a_warning(
    record: MakeRecord,
) -> None:
    """Part 1 gives the date of the opening; part 3 that of an amendment's signature.

    The other part's quote supports another value, so it is not kept.
    """
    opening = {"evidence": quotes("as of January 7, 2019"), "value": "2019-01-07"}
    empty = {"evidence": [], "value": None}
    amendment = {"evidence": quotes("Signed February 1, 2019"), "value": "2019-02-01"}

    merged, problems = merge_records(
        [
            record(effective_date=opening),
            record(effective_date=empty),
            record(effective_date=amendment),
        ]
    )

    assert merged is not None
    assert merged.effective_date.value == date(2019, 1, 7)
    assert quote_texts(merged.effective_date) == ["as of January 7, 2019"]
    assert problems == [
        Problem(
            "merge",
            "parts_disagree",
            "effective_date",
            'The parts give different values. The earliest part\'s, "2019-01-07",'
            ' is kept; the others give "2019-02-01".',
            Severity.WARNING,
        )
    ]


def test_perpetual_and_a_date_disagree(record: MakeRecord) -> None:
    """An end date is not the same as no end."""
    perpetual = {
        "evidence": quotes("shall continue in perpetuity"),
        "value": "perpetual",
    }
    ending = {"evidence": quotes("until December 31, 2025"), "value": "2025-12-31"}

    merged, problems = merge_records(
        [record(expiration_date=perpetual), record(expiration_date=ending)]
    )

    assert merged is not None
    assert merged.expiration_date.value is Perpetual.PERPETUAL
    assert [problem.field for problem in problems] == ["expiration_date"]


def test_a_value_empty_in_every_part_stays_empty(record: MakeRecord) -> None:
    """No part gives a document name; a quote given anyway is kept."""
    untitled = {"evidence": quotes("this Agreement"), "value": None}

    merged, problems = merge_records(
        [record(document_name=untitled), record(document_name=untitled)]
    )

    assert merged is not None
    assert merged.document_name.value is None
    assert quote_texts(merged.document_name) == ["this Agreement"]
    assert problems == []


def test_a_part_without_a_record_is_an_error_and_the_others_are_merged(
    record: MakeRecord,
) -> None:
    """Part 2's text went unread, which a reviewer must know."""
    present = {"evidence": quotes("A shall not compete."), "present": True}

    merged, problems = merge_records([record(), None, record(non_compete=present)])

    assert merged is not None
    assert merged.non_compete.present is True
    assert problems == [
        Problem("merge", "part_without_record", None, "Part 2 of 3 gave no record.")
    ]


def test_no_part_with_a_record_gives_no_record() -> None:
    """Every part's answer failed to load."""
    merged, problems = merge_records([None, None])

    assert merged is None
    assert [problem.rule for problem in problems] == ["part_without_record"] * 2


def test_the_merged_quotes_are_not_the_parts_quotes(record: MakeRecord) -> None:
    """The merged record's check writes pages on its quotes, and not on the parts'."""
    present = {"evidence": quotes("A shall not compete."), "present": True}
    part = record(non_compete=present)

    merged, _ = merge_records([part, record()])
    assert merged is not None
    merged.non_compete.evidence[0].page = 7

    assert part.non_compete.evidence[0].page is None


def test_stored_records_are_merged_and_a_single_one_is_left_as_it_is(
    empty_record: dict[str, Any],
) -> None:
    """A record of one part keeps its pages; parts are merged as the pipeline does."""
    with_page = {"evidence": [{"text": "A shall not compete.", "page": 3}]}
    single = empty_record | {"non_compete": with_page | {"present": True}}
    assert merge_stored_records([single]) is single

    merged = merge_stored_records([empty_record, None, single])
    assert merged is not None
    assert merged["non_compete"] == {
        "evidence": [{"text": "A shall not compete.", "page": None}],
        "present": True,
    }

    assert merge_stored_records([]) is None
