"""A contract's pages drawn as pictures, for a model that reads the pages itself."""

import base64
from io import BytesIO

import pypdfium2

# At 72 dpi the model misread a party's name and a date on a scanned page that it
# read right at 100, so pages are not drawn smaller than this.
DOTS_PER_INCH = 100
JPEG_QUALITY = 60
# A larger page is shrunk to fit this square, so each picture's tokens have a bound.
LONGEST_SIDE = 1400
# The provider's limits for one request: its pictures, and their encoded bytes.
MOST_PICTURES = 120
MOST_ENCODED_BYTES = 10_000_000
SETTINGS = (
    f"{DOTS_PER_INCH} dpi, greyscale, at most {LONGEST_SIDE} pixels a side,"
    f" JPEG quality {JPEG_QUALITY}"
)


class TooManyPagesError(Exception):
    """The pages do not fit in one request as pictures, so another try cannot help."""


def draw_pages(pdf: bytes) -> list[str]:
    """Draws each page of the PDF as a greyscale JPEG, given as a data URL.

    Raises:
        TooManyPagesError: The pictures would pass the provider's limits.
    """
    pictures = []
    encoded_bytes = 0
    with pypdfium2.PdfDocument(pdf) as document:
        if len(document) > MOST_PICTURES:
            raise TooManyPagesError(
                f"{len(document)} pages, over the {MOST_PICTURES} pictures one"
                " request may hold"
            )
        for page in document:
            picture = page.render(scale=DOTS_PER_INCH / 72, grayscale=True).to_pil()
            picture.thumbnail((LONGEST_SIDE, LONGEST_SIDE))
            buffer = BytesIO()
            picture.save(buffer, "JPEG", quality=JPEG_QUALITY)
            encoded = base64.b64encode(buffer.getvalue()).decode()
            encoded_bytes += len(encoded)
            pictures.append(f"data:image/jpeg;base64,{encoded}")
    if encoded_bytes > MOST_ENCODED_BYTES:
        raise TooManyPagesError(
            f"{len(pictures)} pages make {encoded_bytes:,} bytes of pictures, over"
            f" the {MOST_ENCODED_BYTES:,} one request may hold"
        )
    return pictures
