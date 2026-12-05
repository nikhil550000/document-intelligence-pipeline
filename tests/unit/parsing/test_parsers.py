"""Tests for choosing a parser by its name."""

import pytest

from docintel.parsing import pdfium
from docintel.parsing.parsers import parse_pdf, parser_version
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
