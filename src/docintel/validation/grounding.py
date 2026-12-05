"""The third check: every quote must be in the contract, which also gives its page."""

import re
import unicodedata
from collections import Counter
from difflib import SequenceMatcher
from itertools import pairwise

from rapidfuzz import fuzz

from docintel.domain.problems import Problem, Severity
from docintel.domain.record import ContractRecord

LAYER = "grounding"

# A misreading reads a letter or two as others in one place, such as "rn" as "m"
# or "l" as "1". "Carriers" written for "casinos" changes five: a different word.
MOST_LETTERS_MISREAD_IN_ONE_PLACE = 2
# Or it adds or drops one letter. Two added or dropped can be a word, such as "no".
MOST_LETTERS_ADDED_OR_DROPPED = 1
# And at most one letter in ten of a quote, so a short quote cannot pass for
# another word: one letter differing in "Texas" is one in five.
LETTERS_PER_MISREAD_LETTER = 10
# Fewer letters than this matching between two differences match by chance, so
# the differences are one place.
FEWEST_LETTERS_TO_PART_DIFFERENCES = 3
# The passage compared reaches this far past the closest match on each side, so
# a letter added or dropped near a quote's end still lines up.
MARGIN = 10

# A page number, such as `8` or `- 15 -`, or a paragraph number that the PDF keeps
# apart from its text, such as `41.`.
NUMBER_LINE = re.compile(r"\W*\d{1,3}\W*")

# With fewer pages, half of them is one page, where any line would pass for a header.
FEWEST_PAGES_WITH_A_HEADER = 3


def check_grounding(record: ContractRecord, pages: tuple[str, ...]) -> list[Problem]:
    """Looks for every quote in the contract, and writes on it the page it starts on.

    Returns:
        An error for each quote that is not in the contract. It has no page. A
        warning for each quote found only with a letter or two misread, either by
        the model or by the OCR that gave the text.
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
                quote.page = find_misread_page(text, without_furniture)
                if quote.page is not None:
                    message = (
                        "This quote is in the contract only with a letter or two"
                        f' read differently: "{quote.text}"'
                    )
                    problems.append(
                        Problem(
                            LAYER,
                            "quote_misread",
                            field_name,
                            message,
                            Severity.WARNING,
                        )
                    )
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
    return page_at(start, page_texts)


def find_misread_page(text: str, page_texts: list[str]) -> int | None:
    """Gives the page where the text starts with a letter or two misread, or None.

    The closest passage is found, then every place where it differs from the
    text. Each must be small enough to be a misreading, and few enough in all.
    """
    joined = "".join(page_texts)
    if not text or not joined:
        return None
    closest = fuzz.partial_ratio_alignment(text, joined)
    if closest is None:
        return None
    passage_start = max(closest.dest_start - MARGIN, 0)
    passage = joined[passage_start : closest.dest_end + MARGIN]

    matches = []
    matcher = SequenceMatcher(None, text, passage, autojunk=False)
    for match in matcher.get_matching_blocks():
        if match.size >= FEWEST_LETTERS_TO_PART_DIFFERENCES:
            matches.append(match)
    if not matches:
        return None

    # Each place where they differ, as the letters of the text and of the passage
    # there. Before the first match and after the last, the passage is the margin.
    places = [(matches[0].a, 0)]
    for previous, following in pairwise(matches):
        text_letters = following.a - previous.a - previous.size
        passage_letters = following.b - previous.b - previous.size
        places.append((text_letters, passage_letters))
    places.append((len(text) - matches[-1].a - matches[-1].size, 0))

    letters_differing = 0
    for text_letters, passage_letters in places:
        if not is_misreading(text_letters, passage_letters):
            return None
        letters_differing += max(text_letters, passage_letters)
    if letters_differing * LETTERS_PER_MISREAD_LETTER > len(text):
        return None
    text_start = passage_start + matches[0].b - matches[0].a
    return page_at(max(text_start, 0), page_texts)


def is_misreading(text_letters: int, passage_letters: int) -> bool:
    """Says whether one place where a quote and the contract differ is a misreading."""
    if text_letters == 0 or passage_letters == 0:
        return text_letters + passage_letters <= MOST_LETTERS_ADDED_OR_DROPPED
    return max(text_letters, passage_letters) <= MOST_LETTERS_MISREAD_IN_ONE_PLACE


def page_at(position: int, page_texts: list[str]) -> int:
    """Gives the number of the page that a position in the joined pages is on."""
    page_number = 1
    for page_text in page_texts:
        if position < len(page_text):
            break
        position -= len(page_text)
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
