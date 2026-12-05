"""Tests for finding a record's quotes in the text of the contract."""

import json
from typing import Any

import pytest

from docintel.domain.problems import Problem
from docintel.domain.record import ContractRecord
from docintel.validation.grounding import check_grounding


def ground(
    empty_record: dict[str, Any], quote: dict[str, Any], pages: list[str]
) -> tuple[int | None, list[Problem]]:
    """Checks a record with one quote against a contract: its page, and the problems."""
    empty_record["non_compete"] = {"evidence": [quote], "present": True}
    record = ContractRecord.model_validate_json(json.dumps(empty_record))
    problems = check_grounding(record, tuple(pages))
    return record.non_compete.evidence[0].page, problems


PAGES = [
    "This Agreement is made by and between\r\nAlpha Inc. and Beta LLC.",
    "The Distributor shall not\r\ncompete with the Company.",
    "Each party keeps the other’s terms secret — always.",
]


@pytest.mark.parametrize(
    ("quote", "page"),
    [
        ("made by and between\r\nAlpha Inc.", 1),
        # Other capitals, and spaces in place of the line break.
        ("The DISTRIBUTOR shall  not compete with the company.", 2),
        # A straight apostrophe and a hyphen, where the contract has others.
        ("the other's terms secret - always.", 3),
        # From the end of one page to the start of the next.
        ("Alpha Inc. and Beta LLC. The Distributor shall not", 1),
        ("compete with the Company. Each party keeps", 2),
    ],
)
def test_a_quote_is_found_whatever_its_spacing_capitals_and_punctuation(
    empty_record: dict[str, Any], quote: str, page: int
) -> None:
    """It gets the page it starts on, also when it ends on the next one."""
    assert ground(empty_record, {"text": quote}, PAGES) == (page, [])


@pytest.mark.parametrize(
    ("in_the_pdf", "in_the_quote"),
    [
        # `fi` as one character.
        ("may \ufb01le a claim", "may file a claim"),
        # An accent as a character of its own, after its letter.
        ("the Cafe\u0301 Company", "the Caf\u00e9 Company"),
    ],
)
def test_letters_the_pdf_holds_in_another_form_are_found(
    empty_record: dict[str, Any], in_the_pdf: str, in_the_quote: str
) -> None:
    """A PDF and a model can write the same letters as different characters."""
    assert ground(empty_record, {"text": in_the_quote}, [in_the_pdf]) == (1, [])


def test_a_quote_found_twice_gets_the_page_of_the_first_place(
    empty_record: dict[str, Any],
) -> None:
    """The same sentence on pages 2 and 3 is quoted from page 2."""
    pages = ["A title.", "Time is of the essence.", "Time is of the essence."]

    page, _ = ground(empty_record, {"text": "Time is of the essence"}, pages)

    assert page == 2


def test_a_quote_that_is_not_in_the_contract_is_an_error_and_has_no_page(
    empty_record: dict[str, Any],
) -> None:
    """The problem names the field and holds the quote, so it can be corrected."""
    page, problems = ground(empty_record, {"text": "Beta never competes."}, PAGES)

    assert page is None
    assert problems == [
        Problem(
            "grounding",
            "quote_not_found",
            "non_compete",
            'This quote is not in the contract: "Beta never competes."',
        )
    ]


@pytest.mark.parametrize(
    "quote",
    [
        # Reworded at its start, and shortened in its middle.
        "Beta shall not compete with the Company.",
        "made between Alpha Inc. and Beta LLC.",
        # Nothing to look for.
        "",
        "[***]",
    ],
)
def test_words_changed_or_left_out_are_not_found(
    empty_record: dict[str, Any], quote: str
) -> None:
    """Only spacing, capitals and punctuation may differ from the contract."""
    page, problems = ground(empty_record, {"text": quote}, PAGES)

    assert page is None
    assert len(problems) == 1


@pytest.mark.parametrize(
    "number_line", ["8", "29", " -6-", "                - 15 -", "41.\r\n42.\r\n43."]
)
def test_a_quote_may_skip_a_line_that_is_only_a_number(
    empty_record: dict[str, Any], number_line: str
) -> None:
    """Page numbers, and paragraph numbers the PDF keeps apart from their text."""
    pages = [f"Neither party is liable to the\r\n{number_line}\r\nother party."]
    quote = {"text": "liable to the other party."}

    assert ground(empty_record, quote, pages) == (1, [])


def test_a_quote_may_skip_a_header_and_a_footer(empty_record: dict[str, Any]) -> None:
    """Between its two pages stand the footer of one and the header of the other."""
    pages = []
    for number, text in enumerate(["A title.", "It shall pay", "in full."], start=1):
        pages.append(
            f"CONFIDENTIAL TREATMENT REQUESTED\r\n{text}\r\n"
            f"Page {number} of 3\r\nSource: ALPHA INC, S-1/A, 5/3/1999"
        )

    assert ground(empty_record, {"text": "It shall pay in full."}, pages) == (2, [])


def test_a_quote_may_also_hold_the_page_number_where_the_text_has_it(
    empty_record: dict[str, Any],
) -> None:
    """The contract as it was read is looked in first."""
    pages = ["A title.", "liable to the\r\n8\r\nother party."]
    quote = {"text": "liable to the 8 other party."}

    assert ground(empty_record, quote, pages) == (2, [])


@pytest.mark.parametrize(
    "pages",
    [
        # An amount is part of the contract, also when every page has one on a line.
        ["It shall pay\r\n5,000\r\neach month.", "Or\r\n6,000", "Or\r\n7,000"],
        # Nor is a number of four digits a page number.
        ["It shall pay\r\n2000\r\neach month.", "Then", "ends."],
        # A line on three pages of eight is no header.
        ["It shall pay\r\nno later than noon\r\neach month."]
        + ["no later than noon"] * 2
        + ["Then it ends."] * 5,
        # Half of two pages is one page, which says nothing about a header.
        ["It shall pay\r\nno later than noon\r\neach month.", "Then it ends."],
    ],
)
def test_a_quote_may_not_skip_a_line_of_the_contract(
    empty_record: dict[str, Any], pages: list[str]
) -> None:
    """Only lines that belong to the page can be left out of a quote."""
    page, _ = ground(empty_record, {"text": "It shall pay each month."}, pages)

    assert page is None


def test_a_page_the_model_gives_is_replaced(empty_record: dict[str, Any]) -> None:
    """The page is what the search found, whatever the model says."""
    found = {"text": "Alpha Inc.", "page": 9}
    not_found = {"text": "Gamma Corp.", "page": 9}

    assert ground(empty_record, found, PAGES)[0] == 1
    assert ground(empty_record, not_found, PAGES)[0] is None


def test_the_quotes_of_every_field_are_looked_for(
    empty_record: dict[str, Any],
) -> None:
    """Each quote not found is a problem of its own, named by its field."""
    for field_name in ["document_name", "parties", "effective_date", "insurance"]:
        empty_record[field_name]["evidence"] = [{"text": "not there"}, {"text": "nor"}]
    record = ContractRecord.model_validate_json(json.dumps(empty_record))

    problems = check_grounding(record, tuple(PAGES))

    assert [problem.field for problem in problems] == [
        "document_name",
        "document_name",
        "parties",
        "parties",
        "effective_date",
        "effective_date",
        "insurance",
        "insurance",
    ]


MISREAD_PAGES = [
    "Preamble of the contract.",
    "The Company shall not engage in the same or similar promotion with any other"
    " online casinos from June 1, 1999 through June 1, 2000, under this Agreernent.",
]


@pytest.mark.parametrize(
    "quote",
    [
        # OCR read "m" as "rn", and the model wrote the word as it should be.
        "shall not engage in the same or similar promotion with any other online"
        " casinos from June 1, 1999 through June 1, 2000, under this Agreement.",
        # "l" read as "1".
        "shall not engage in the same or simi1ar promotion with any other online"
        " casinos from June 1, 1999 through June 1, 2000",
        # A letter added, as a model can when it reads a picture.
        "shall not engage in the same or similar promotions with any other online"
        " casinos from June 1, 1999 through June 1, 2000",
    ],
)
def test_a_quote_with_a_letter_or_two_misread_is_found_and_marked(
    empty_record: dict[str, Any], quote: str
) -> None:
    """Found on its page, with a warning that the report counts, and no error."""
    page, problems = ground(empty_record, {"text": quote}, MISREAD_PAGES)

    assert page == 2
    assert [(problem.rule, problem.severity.value) for problem in problems] == [
        ("quote_misread", "warning")
    ]


@pytest.mark.parametrize(
    "quote",
    [
        # A word changed: five letters in one place.
        "shall not engage in the same or similar promotion with any other online"
        " carriers from June 1, 1999 through June 1, 2000",
        # A figure and a word changed, each a little.
        "shall not engage in the same or similar promotion with any other online"
        " casinos from June 3, 1999 thru June 1, 2000",
        # Two letters dropped, "online" as "line", which can be a word, such as "no".
        "shall not engage in the same or similar promotion with any other line"
        " casinos from June 1, 1999 through June 1, 2000",
        # Short: one letter is one in seven.
        "Compane",
    ],
)
def test_a_quote_with_a_word_changed_is_not_found(
    empty_record: dict[str, Any], quote: str
) -> None:
    """A changed word is an error, as a quote that is not in the contract at all."""
    page, problems = ground(empty_record, {"text": quote}, MISREAD_PAGES)

    assert page is None
    assert [problem.rule for problem in problems] == ["quote_not_found"]
