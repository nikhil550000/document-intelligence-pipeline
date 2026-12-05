"""Tests for reading a PDF's text page by page with Docling."""

from collections.abc import Callable

import pytest

from docintel.parsing.docling import parse_pdf

# Docling and its models are a large install, so these run in a CI job of their own.
pytestmark = pytest.mark.docling


def test_each_page_gives_its_own_text_in_page_order(
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """Docling's pages are the PDF's pages, a blank one included."""
    parsed = parse_pdf(pdf_of_pages(["First page.", "", "Third page."]))

    assert parsed.pages == ("First page.", "", "Third page.")
    assert parsed.parser == "docling"
    assert parsed.parser_version.startswith("docling-slim ")
    assert parsed.seconds > 0


def test_a_paragraph_running_on_to_a_later_page_stays_on_the_page_it_starts(
    three_page_pdf: bytes,
) -> None:
    """With no full stop, Docling reads the third page's line as the same paragraph."""
    parsed = parse_pdf(three_page_pdf)

    assert parsed.pages == ("First page Third page", "", "")
