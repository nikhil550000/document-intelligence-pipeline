"""Tests for splitting a long contract into parts, at one byte a token for easy sums."""

import pytest

from docintel.extraction.split import (
    OPENING_TOKENS,
    is_heading,
    split_contract,
)

OPENING = "Agreement between Acme Inc. and Beta LLC, dated May 1, 2020.\n"


def section(number: int, words: int) -> str:
    """A numbered section of about six bytes a word."""
    return f"{number}. Heading\n" + "word " * words + "\n"


def sent_size(pages: tuple[str, ...]) -> int:
    """The bytes of a part as the request holds it: its pages joined by blank lines."""
    return len("\n\n".join(pages).encode())


def bodies(parts_pages: list[tuple[str, ...]]) -> str:
    """The parts' text with the repeated opening taken off every part but the first."""
    text = "".join(parts_pages[0])
    for pages in parts_pages[1:]:
        assert pages[0] == OPENING
        text += "".join(pages[1:])
    return text


def test_a_contract_that_fits_is_one_part_with_its_pages_unchanged() -> None:
    """Its request is then the same as a whole contract's, so its answer is cached."""
    pages = (OPENING + section(1, 10), section(2, 10))

    parts = split_contract(pages, max_tokens=10_000, bytes_per_token=1.0)

    assert len(parts) == 1
    assert parts[0].pages == pages
    assert parts[0].page_numbers == (1, 2)


def test_parts_start_at_sections_and_carry_the_opening() -> None:
    """Three sections of about 300 bytes, a window of 500: one section a part."""
    pages = (OPENING + section(1, 50) + section(2, 50), section(3, 50))

    parts = split_contract(pages, max_tokens=500, bytes_per_token=1.0)

    assert len(parts) == 3
    assert parts[0].pages[0].startswith(OPENING + "1. Heading")
    assert parts[1].pages == (OPENING, section(2, 50))
    assert parts[1].page_numbers == (1, 1)
    assert parts[2].pages == (OPENING, section(3, 50))
    assert parts[2].page_numbers == (1, 2)
    for part in parts:
        assert part.cut_at == "section"
        assert sent_size(part.pages) <= 500
    assert bodies([part.pages for part in parts]) == "".join(pages)


def test_a_title_in_capitals_does_not_end_the_opening() -> None:
    """The parties come after the title, so the opening runs to the first number."""
    title = "LICENSE AGREEMENT\n"
    pages = (title + OPENING + section(1, 50), section(2, 50))

    parts = split_contract(pages, max_tokens=500, bytes_per_token=1.0)

    assert parts[1].pages[0] == title + OPENING


def test_without_a_numbered_section_on_page_one_the_opening_is_its_first_lines() -> (
    None
):
    """A thousand tokens of the first page, at most, cut at a line end."""
    line = "x" * 99 + "\n"
    first_page = line * 15
    pages = (first_page, section(1, 100), section(2, 100))

    parts = split_contract(pages, max_tokens=1800, bytes_per_token=1.0)

    assert parts[1].pages[0] == line * (OPENING_TOKENS // len(line))


def test_a_section_too_long_is_cut_at_blank_lines_then_line_ends_then_characters() -> (
    None
):
    """Each cut is recorded, so a part that starts inside a section can be counted."""
    long_line = "y" * 250 + "\n"
    short_lines = ("z" * 59 + "\n") * 5
    pages = (OPENING + "1. Heading\n" + "a" * 80 + "\n\n" + short_lines + long_line,)

    parts = split_contract(pages, max_tokens=200, bytes_per_token=1.0)

    cuts = [part.cut_at for part in parts]
    assert cuts[0] == "section"
    assert "blank line" in cuts
    assert "line end" in cuts
    assert "characters" in cuts
    for part in parts:
        assert sent_size(part.pages) <= 200
    assert bodies([part.pages for part in parts]) == "".join(pages)


def test_the_page_join_is_counted_in_a_parts_size() -> None:
    """Many small pages: every blank line put between them when sent counts."""
    pages = (OPENING,) + tuple(f"{number}. Item\n" for number in range(1, 60))

    parts = split_contract(pages, max_tokens=150, bytes_per_token=1.0)

    assert len(parts) > 1
    for part in parts:
        assert sent_size(part.pages) <= 150
    assert bodies([part.pages for part in parts]) == "".join(pages)


@pytest.mark.parametrize(
    "line",
    [
        "1. Definitions\n",
        "12.3 Term of the Agreement\n",
        "  4.1. Payment\n",
        "(a) the Licensee shall\n",
        "Section 5. Notices\n",
        "ARTICLE IV\n",
        "article 12 - miscellaneous\n",
        "GOVERNING LAW\n",
    ],
)
def test_a_heading_starts_a_section(line: str) -> None:
    """A number, a section's or article's name, or a short line in capitals."""
    assert is_heading(line)


@pytest.mark.parametrize(
    "line",
    [
        "30 days after the Effective Date\n",
        "the parties agree that\n",
        "THE LICENSEE SHALL NOT SELL ANY PRODUCT OUTSIDE THE TERRITORY AT ALL\n",
        "No.\n",
        "\n",
    ],
)
def test_other_lines_do_not(line: str) -> None:
    """A number with no dot, a sentence, a long line in capitals, too few letters."""
    assert not is_heading(line)
