"""Tests for making scanned-looking copies of a PDF."""

import hashlib

from docintel.parsing.pdfium import parse_pdf
from docintel.parsing.scanned_copy import make_scanned_copy


def test_a_copy_has_the_pages_of_its_pdf_and_no_text(three_page_pdf: bytes) -> None:
    """Every page is a picture, so PDFium, which does no OCR, reads nothing."""
    copy = make_scanned_copy(three_page_pdf, "a" * 64)

    assert parse_pdf(copy).pages == ("", "", "")


def test_the_same_pdf_always_gives_the_same_bytes(three_page_pdf: bytes) -> None:
    """The random choices come from the PDF's hash and a fixed seed only."""
    sha256 = hashlib.sha256(three_page_pdf).hexdigest()

    first = make_scanned_copy(three_page_pdf, sha256)
    second = make_scanned_copy(three_page_pdf, sha256)
    other = make_scanned_copy(three_page_pdf, "b" * 64)

    assert first == second
    assert first != other
