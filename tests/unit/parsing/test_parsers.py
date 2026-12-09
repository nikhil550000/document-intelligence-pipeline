"""Tests for choosing a parser by its name, and for an upload."""

from collections.abc import Callable

import pytest

from docintel.parsing import pdfium
from docintel.parsing.parsers import choose_parser, parse_pdf, parser_version
from docintel.parsing.scanned_copy import make_scanned_copy
from docintel.pipeline import run_config_from


def test_a_parser_is_found_by_its_name(three_page_pdf: bytes) -> None:
    """The name in a run's configuration gives that parser's text and version."""
    parsed = parse_pdf("pdfium", three_page_pdf)

    assert parsed.pages == ("First page", "", "Third page")
    assert parser_version("pdfium") == pdfium.PARSER_VERSION


def test_a_name_no_parser_has_is_refused(three_page_pdf: bytes) -> None:
    """A misspelt name fails at once, before anything is read or queued."""
    with pytest.raises(ValueError, match="no parser is named pdfum"):
        parse_pdf("pdfum", three_page_pdf)
    with pytest.raises(ValueError, match="no parser is named pdfum"):
        parser_version("pdfum")
    with pytest.raises(ValueError, match="no parser is named pdfum"):
        run_config_from({"parser": "pdfum"})


@pytest.mark.parametrize(
    ("page_texts", "expected"),
    [
        (["Alpha agrees"] * 11 + [""], ("pdfium", 11 / 12)),
        (["Alpha agrees", ""], ("pdfium", 0.5)),
        (["Alpha agrees", "", ""], ("docling", 1 / 3)),
        # A page number alone is not text to answer from.
        (["Alpha agrees", "12", "13"], ("docling", 1 / 3)),
    ],
    ids=["one blank page in twelve", "half", "a third", "page numbers"],
)
def test_an_upload_is_read_by_docling_when_most_pages_have_no_text(
    pdf_of_pages: Callable[[list[str]], bytes],
    page_texts: list[str],
    expected: tuple[str, float],
) -> None:
    """Half the pages with text is enough for PDFium."""
    assert choose_parser(pdf_of_pages(page_texts)) == expected


def test_a_scan_is_read_by_docling(three_page_pdf: bytes) -> None:
    """Pictures of pages hold no text layer at all."""
    scan = make_scanned_copy(three_page_pdf, "a" * 64)

    assert choose_parser(scan) == ("docling", 0.0)
