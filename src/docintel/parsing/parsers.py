"""Every parser by name, so that a run's configuration can choose one."""

from docintel.parsing import docling, pdfium
from docintel.parsing.parsed_text import ParsedText

PARSER_NAMES = (pdfium.PARSER_NAME, docling.PARSER_NAME)


def parser_version(parser: str) -> str:
    """Gives the version of the named parser installed here.

    Raises:
        ValueError: No parser has that name.
        PackageNotFoundError: The parser is not installed here.
    """
    if parser == pdfium.PARSER_NAME:
        return pdfium.PARSER_VERSION
    if parser == docling.PARSER_NAME:
        return docling.parser_version()
    raise ValueError(f"no parser is named {parser}")


def parse_pdf(parser: str, pdf: bytes) -> ParsedText:
    """Reads the PDF's text, page by page, with the named parser.

    Raises:
        ValueError: No parser has that name.
    """
    if parser == pdfium.PARSER_NAME:
        return pdfium.parse_pdf(pdf)
    if parser == docling.PARSER_NAME:
        return docling.parse_pdf(pdf)
    raise ValueError(f"no parser is named {parser}")


def choose_parser(pdf: bytes) -> tuple[str, float]:
    """Picks the parser for an upload: Docling when most pages have no text layer.

    PDFium reads a text layer in a fraction of a second; Docling reads a scan by
    OCR in seconds a page. A page with text counts when PDFium finds a letter on
    it. Fewer than half such pages makes Docling read the PDF: a contract with
    one scanned signature page in twelve is still read by PDFium.

    Returns:
        The parser's name, and the share of pages on which PDFium found text.

    Raises:
        pypdfium2.PdfiumError: The file does not open as a PDF of one page or more.
    """
    pages = pdfium.parse_pdf(pdf).pages
    pages_with_text = 0
    for page in pages:
        if any(character.isalpha() for character in page):
            pages_with_text += 1
    share = pages_with_text / len(pages)
    if share < 0.5:
        return docling.PARSER_NAME, share
    return pdfium.PARSER_NAME, share
