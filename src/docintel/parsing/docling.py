"""Read a PDF with Docling: layout analysis, and OCR where the PDF has no text."""

import time
from functools import cache
from importlib.metadata import version
from io import BytesIO
from typing import TYPE_CHECKING

from docintel.parsing.parsed_text import ParsedText

if TYPE_CHECKING:
    from docling.document_converter import DocumentConverter

PARSER_NAME = "docling"
# Docling's default: a region is read by OCR only when the PDF has no text there.
SETTINGS = "RapidOCR on regions without PDF text"


def parser_version() -> str:
    """Names the installed Docling and OCR engine, read without loading them.

    Raises:
        PackageNotFoundError: Docling is not installed.
    """
    return (
        f"docling-slim {version('docling-slim')}, rapidocr {version('rapidocr')},"
        f" {SETTINGS}"
    )


@cache
def converter() -> "DocumentConverter":
    """Loads Docling and its models once, as loading takes seconds."""
    # Imported here, so that the worker image, which has no Docling, can still
    # import this module to name the parser.
    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import PdfPipelineOptions, RapidOcrOptions
    from docling.document_converter import DocumentConverter, PdfFormatOption

    options = PdfPipelineOptions(do_ocr=True, ocr_options=RapidOcrOptions())
    return DocumentConverter(
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)}
    )


def parse_pdf(pdf: bytes) -> ParsedText:
    """Returns the text of each page of the PDF, in page order.

    Running headers and footers are left out, as Docling marks them apart.
    """
    from docling.datamodel.base_models import DocumentStream

    docling_converter = converter()
    start = time.perf_counter()
    result = docling_converter.convert(
        DocumentStream(name="contract.pdf", stream=BytesIO(pdf))
    )
    document = result.document
    pages = []
    # Docling numbers pages from 1, and keeps a page that gave no text.
    for page_number in range(1, len(document.pages) + 1):
        # OCR text of a scanned page sits inside a picture, so pictures are read.
        text = document.export_to_text(page_no=page_number, traverse_pictures=True)
        pages.append(text)
    return ParsedText(
        pages=tuple(pages),
        parser=PARSER_NAME,
        parser_version=parser_version(),
        seconds=time.perf_counter() - start,
    )
