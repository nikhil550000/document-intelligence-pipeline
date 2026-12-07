"""Splits a contract too long for one request into parts that each fit.

A part is cut where a section starts when it can be. The contract's opening, which
names the parties and the dates, is put in front of every part after the first,
so each part can be read on its own.
"""

import re
from dataclasses import dataclass

# The title, the parties and the dates come before the first section; more than
# this is no longer an opening.
OPENING_TOKENS = 1000

NUMBERED_HEADING = re.compile(r"^\s*(\d{1,2}\.(\d{1,2}\.?)*|\([a-z0-9]{1,4}\))\s+\S")
NAMED_HEADING = re.compile(r"^\s*(section|article)\s+(\d+|[ivxlc]+)\b", re.IGNORECASE)
# A heading in capitals is short; a longer line in capitals is a sentence.
LONGEST_CAPITALS_HEADING = 60

# Pages are joined by a blank line when they are sent.
PAGE_JOIN = "\n\n"


@dataclass(frozen=True)
class Line:
    """One line of the contract, with its line end, and the page it is on."""

    page_index: int
    text: str


@dataclass(frozen=True)
class Piece:
    """Lines that go into a part together, and how they were cut from the rest."""

    lines: tuple[Line, ...]
    # "section", "blank line", "line end" or "characters".
    cut_at: str


@dataclass(frozen=True)
class Part:
    """One request's share of a contract.

    `pages` is what is sent, a page's share of the part each; `page_numbers` says
    which page of the contract each came from, counted from 1.
    """

    pages: tuple[str, ...]
    page_numbers: tuple[int, ...]
    # How this part was cut from the one before: "section" when it starts one.
    cut_at: str


def split_contract(
    pages: tuple[str, ...], max_tokens: int, bytes_per_token: float
) -> list[Part]:
    """Splits the contract into parts of at most `max_tokens` each.

    A contract that fits is one part with its pages unchanged, so that its request
    is the same as a whole contract's.

    Args:
        pages: The contract's text, one string per page.
        max_tokens: The most tokens of contract one request may hold.
        bytes_per_token: The fewest bytes of text one of the model's tokens holds.
    """
    max_bytes = int(max_tokens * bytes_per_token)
    if size_of_pages(pages) <= max_bytes:
        page_numbers = tuple(range(1, len(pages) + 1))
        return [Part(pages, page_numbers, "section")]

    lines = read_lines(pages)
    opening = find_opening(lines, int(OPENING_TOKENS * bytes_per_token))
    # Every part after the first carries the opening and the join after it.
    body_bytes = max_bytes - size_of_lines(opening) - len(PAGE_JOIN)
    pieces = cut_into_pieces(lines, body_bytes)

    parts: list[Part] = []
    current: list[Piece] = []
    for piece in pieces:
        longer = make_part([*current, piece], opening, is_first=not parts)
        if current and size_of_pages(longer.pages) > max_bytes:
            parts.append(make_part(current, opening, is_first=not parts))
            current = []
        current.append(piece)
    parts.append(make_part(current, opening, is_first=not parts))
    return parts


def read_lines(pages: tuple[str, ...]) -> list[Line]:
    """Gives every line of every page, each with its line end, in order."""
    lines = []
    for page_index, page in enumerate(pages):
        for text in page.splitlines(keepends=True):
            lines.append(Line(page_index, text))
    return lines


def is_heading(text: str) -> bool:
    """Says whether a line starts a section: a number, a name, or short capitals."""
    if starts_numbered_section(text):
        return True
    stripped = text.strip()
    if len(stripped) > LONGEST_CAPITALS_HEADING:
        return False
    letters = [character for character in stripped if character.isalpha()]
    if len(letters) < 3:
        return False
    return all(letter.isupper() for letter in letters)


def starts_numbered_section(text: str) -> bool:
    """Says whether a line starts with a section's number or its name and number."""
    return bool(NUMBERED_HEADING.match(text) or NAMED_HEADING.match(text))


def find_opening(lines: list[Line], max_bytes: int) -> list[Line]:
    """Gives the lines before the first numbered section, if it is on the first page.

    Otherwise, or when they are too long, the first page's first lines that fit.
    A title in capitals does not end the opening, as the parties come after it.
    """
    first_page = []
    for line in lines:
        if line.page_index == 0:
            first_page.append(line)
    candidates = first_page
    for position, line in enumerate(first_page):
        if starts_numbered_section(line.text):
            candidates = first_page[:position]
            break
    opening: list[Line] = []
    for line in candidates:
        if size_of_lines([*opening, line]) > max_bytes:
            break
        opening.append(line)
    return opening


def cut_into_pieces(lines: list[Line], max_bytes: int) -> list[Piece]:
    """Cuts the contract into its sections, and a section too long into pieces."""
    sections: list[list[Line]] = []
    for line in lines:
        if not sections or is_heading(line.text):
            sections.append([])
        sections[-1].append(line)

    pieces = []
    for section in sections:
        if size_of_lines(section) <= max_bytes:
            pieces.append(Piece(tuple(section), "section"))
        else:
            pieces += cut_section(section, max_bytes)
    return pieces


def cut_section(section: list[Line], max_bytes: int) -> list[Piece]:
    """Cuts a section at blank lines, then at line ends, then a long line anywhere."""
    pieces = []
    for block_number, block in enumerate(cut_at_blank_lines(section)):
        cut_at = "blank line"
        if block_number == 0:
            cut_at = "section"
        if size_of_lines(block) <= max_bytes:
            pieces.append(Piece(tuple(block), cut_at))
            continue
        for line_number, line in enumerate(block):
            if line_number > 0:
                cut_at = "line end"
            for text_number, text in enumerate(cut_at_characters(line.text, max_bytes)):
                if text_number > 0:
                    cut_at = "characters"
                pieces.append(Piece((Line(line.page_index, text),), cut_at))
    return pieces


def cut_at_blank_lines(section: list[Line]) -> list[list[Line]]:
    """Splits a section into blocks, each ending with the blank line after it."""
    blocks: list[list[Line]] = [[]]
    for line in section:
        blocks[-1].append(line)
        if not line.text.strip():
            blocks.append([])
    if not blocks[-1]:
        blocks.pop()
    return blocks


def cut_at_characters(text: str, max_bytes: int) -> list[str]:
    """Splits a line into pieces of at most `max_bytes`, never inside a character."""
    pieces = []
    while len(text.encode()) > max_bytes:
        # A character cut in half by the byte limit is left for the next piece.
        piece = text.encode()[:max_bytes].decode(errors="ignore")
        pieces.append(piece)
        text = text[len(piece) :]
    pieces.append(text)
    return pieces


def make_part(pieces: list[Piece], opening: list[Line], is_first: bool) -> Part:
    """Puts pieces together into a part, behind the opening unless it is the first."""
    body: list[Line] = []
    for piece in pieces:
        body += piece.lines
    pages: list[str] = []
    page_numbers: list[int] = []
    if not is_first and opening:
        # The opening is a page entry of its own, so the body never runs into it.
        add_lines(pages, page_numbers, opening)
        pages.append("")
        page_numbers.append(body[0].page_index + 1)
    add_lines(pages, page_numbers, body)
    return Part(tuple(pages), tuple(page_numbers), pieces[0].cut_at)


def add_lines(pages: list[str], page_numbers: list[int], lines: list[Line]) -> None:
    """Adds lines to the part's pages, starting a new entry where the page changes."""
    for line in lines:
        page_number = line.page_index + 1
        if not pages or page_numbers[-1] != page_number:
            pages.append("")
            page_numbers.append(page_number)
        pages[-1] += line.text


def size_of_pages(pages: tuple[str, ...]) -> int:
    """Gives the bytes of the text as it is sent, its pages joined by blank lines."""
    return len(PAGE_JOIN.join(pages).encode())


def size_of_lines(lines: list[Line] | tuple[Line, ...]) -> int:
    """Gives the bytes of the lines as they are sent, a join where the page changes."""
    total = 0
    for position, line in enumerate(lines):
        total += len(line.text.encode())
        if position > 0 and line.page_index != lines[position - 1].page_index:
            total += len(PAGE_JOIN)
    return total
