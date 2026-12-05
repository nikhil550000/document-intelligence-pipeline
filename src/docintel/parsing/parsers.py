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
