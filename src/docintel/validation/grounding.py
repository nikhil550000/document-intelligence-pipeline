"""The third check: every quote must be in the contract, which also gives its page."""

import re
import unicodedata
from collections import Counter

from docintel.domain.problems import Problem
from docintel.domain.record import ContractRecord

LAYER = "grounding"

# A page number, such as `8` or `- 15 -`, or a paragraph number that the PDF keeps
# apart from its text, such as `41.`.
NUMBER_LINE = re.compile(r"\W*\d{1,3}\W*")

# With fewer pages, half of them is one page, where any line would pass for a header.
FEWEST_PAGES_WITH_A_HEADER = 3


def check_grounding(record: ContractRecord, pages: tuple[str, ...]) -> list[Problem]:
    """Looks for every quote in the contract, and writes on it the page it starts on.

    Returns:
        An error for each quote that is not in the contract. It has no page.
    """
    as_read = [comparable(page) for page in pages]
    without_furniture = [comparable(page) for page in remove_page_furniture(pages)]

    problems = []
    for field_name in ContractRecord.model_fields:
        for quote in getattr(record, field_name).evidence:
            text = comparable(quote.text)
            quote.page = find_page(text, as_read)
            if quote.page is None:
                quote.page = find_page(text, without_furniture)
            if quote.page is None:
                message = f'This quote is not in the contract: "{quote.text}"'
                problems.append(Problem(LAYER, "quote_not_found", field_name, message))
    return problems


def comparable(text: str) -> str:
    """Keeps only the letters and digits, in lower case."""
    # Normalised first, because a PDF can hold a letter and its accent apart.
    normalised = unicodedata.normalize("NFKC", text).casefold()
    return "".join(filter(str.isalnum, normalised))


def find_page(text: str, page_texts: list[str]) -> int | None:
    """Gives the number of the page where the text first starts, or None.

    The text may run from one page into the next.
    """
    start = "".join(page_texts).find(text)
    # An empty text would be found everywhere.
    if not text or start == -1:
        return None
    page_number = 1
    for page_text in page_texts:
        if start < len(page_text):
            break
        start -= len(page_text)
        page_number += 1
    return page_number


def remove_page_furniture(pages: tuple[str, ...]) -> list[str]:
    """Takes out the lines that belong to the page and not to the contract.

    A sentence that runs over the end of a page has them in its middle, and a
    quote of the sentence leaves them out.
    """
    running_lines = find_running_lines(pages)
    pages_without = []
    for page in pages:
        kept = []
        for line in page.splitlines():
            if NUMBER_LINE.fullmatch(line) or letters(line) in running_lines:
                continue
            kept.append(line)
        pages_without.append("\n".join(kept))
    return pages_without


def find_running_lines(pages: tuple[str, ...]) -> set[str]:
    """Gives the letters of each header and footer: a line on half of the pages or more.

    Its numbers are left out, so `Page 19 of 80` and `Page 20 of 80` are one line.
    """
    pages_with_line: Counter[str] = Counter()
    for page in pages:
        pages_with_line.update({letters(line) for line in page.splitlines()})
    running_lines = set()
    for line, count in pages_with_line.items():
        # A line with no letters may be an amount, which belongs to the contract.
        if not line:
            continue
        if count >= FEWEST_PAGES_WITH_A_HEADER and count >= len(pages) / 2:
            running_lines.add(line)
    return running_lines


def letters(line: str) -> str:
    """Keeps only the letters of a line, in lower case."""
    return "".join(filter(str.isalpha, line.casefold()))
