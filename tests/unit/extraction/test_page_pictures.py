"""Tests for drawing a contract's pages as pictures."""

import base64
from collections.abc import Callable
from io import BytesIO

import pytest
from PIL import Image

from docintel.extraction import page_pictures
from docintel.extraction.page_pictures import (
    LONGEST_SIDE,
    TooManyPagesError,
    draw_pages,
)
from docintel.extraction.request import ModelSettings, build_picture_request

PREFIX = "data:image/jpeg;base64,"


def test_each_page_is_drawn_as_a_greyscale_jpeg(
    pdf_of_pages: Callable[[list[str]], bytes],
) -> None:
    """Two pages give two pictures, the same each time, so the request is too."""
    pdf = pdf_of_pages(["First page.", "Second page."])

    pictures = draw_pages(pdf)

    assert len(pictures) == 2
    assert pictures[0].startswith(PREFIX)
    picture = Image.open(BytesIO(base64.b64decode(pictures[0].removeprefix(PREFIX))))
    assert picture.format == "JPEG"
    assert picture.mode == "L"
    assert max(picture.size) <= LONGEST_SIDE
    assert draw_pages(pdf) == pictures


def test_more_pages_than_one_request_holds_are_refused(
    pdf_of_pages: Callable[[list[str]], bytes], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Three pages against a limit of two pictures."""
    monkeypatch.setattr(page_pictures, "MOST_PICTURES", 2)

    with pytest.raises(TooManyPagesError, match="3 pages, over the 2 pictures"):
        draw_pages(pdf_of_pages(["One.", "Two.", "Three."]))


def test_pictures_too_large_for_one_request_are_refused(
    pdf_of_pages: Callable[[list[str]], bytes], monkeypatch: pytest.MonkeyPatch
) -> None:
    """A page's picture takes more than the thousand bytes allowed here."""
    monkeypatch.setattr(page_pictures, "MOST_ENCODED_BYTES", 1000)

    with pytest.raises(TooManyPagesError, match="over the 1,000 one request"):
        draw_pages(pdf_of_pages(["One."]))


def test_the_pictures_are_the_users_message_in_page_order() -> None:
    """Instructions first, then one picture part for each page."""
    settings = ModelSettings(model="a-model", max_tokens=10, reasoning_effort="none")

    request = build_picture_request(settings, 1, [PREFIX + "AAAA", PREFIX + "BBBB"])

    system, user = request["messages"]
    assert system["role"] == "system"
    assert user["content"] == [
        {"type": "image_url", "image_url": {"url": PREFIX + "AAAA"}},
        {"type": "image_url", "image_url": {"url": PREFIX + "BBBB"}},
    ]
    assert request["response_format"]["type"] == "json_schema"
