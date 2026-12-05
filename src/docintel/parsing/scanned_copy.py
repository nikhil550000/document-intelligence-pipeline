"""Scanned-looking copies of a PDF: each page a slightly turned, grainy picture."""

import random
from io import BytesIO

import pypdfium2
from PIL import Image, ImageFilter

# Roughly what an office scanner gives, so OCR is tested and still has a chance.
DOTS_PER_INCH = 150
MOST_DEGREES_TURNED = 1.5
BLUR_RADIUS = 0.6
# How far each pixel is pulled toward a random shade of grey, from 0 to 1.
GRAIN = 0.08
# Grain hardly compresses: at this JPEG quality a page is about 140 KB, near a
# scanner's, and the longest contract stays under 20 MB.
JPEG_QUALITY = 50
SEED = 1
SETTINGS = (
    f"{DOTS_PER_INCH} dpi, greyscale, turned up to {MOST_DEGREES_TURNED} degrees,"
    f" blur {BLUR_RADIUS}, grain {GRAIN}, JPEG quality {JPEG_QUALITY}, seed {SEED}"
)


def make_scanned_copy(pdf: bytes, sha256: str) -> bytes:
    """Draws every page of the PDF as a picture, so the copy has no text in it.

    Args:
        pdf: The PDF.
        sha256: The PDF's hash. With the seed, it sets every random choice, so
            the same PDF always gives the same bytes.

    Returns:
        A PDF of as many pages, each the same size as the original's.
    """
    chooser = random.Random(f"{SEED} {sha256}")
    pictures = []
    with pypdfium2.PdfDocument(pdf) as document:
        for page in document:
            bitmap = page.render(scale=DOTS_PER_INCH / 72, grayscale=True)
            pictures.append(roughen(bitmap.to_pil(), chooser))
    copy = BytesIO()
    # No dates, as a date would make each copy's bytes differ.
    pictures[0].save(
        copy,
        "PDF",
        save_all=True,
        append_images=pictures[1:],
        resolution=DOTS_PER_INCH,
        quality=JPEG_QUALITY,
        creationDate=None,
        modDate=None,
    )
    return copy.getvalue()


def roughen(picture: Image.Image, chooser: random.Random) -> Image.Image:
    """Turns the page a little, adds grain, and blurs it, as a scanner would."""
    angle = chooser.uniform(-MOST_DEGREES_TURNED, MOST_DEGREES_TURNED)
    turned = picture.rotate(angle, resample=Image.Resampling.BICUBIC, fillcolor=255)
    noise_bytes = chooser.randbytes(turned.width * turned.height)
    noise = Image.frombytes("L", turned.size, noise_bytes)
    grainy = Image.blend(turned, noise, GRAIN)
    return grainy.filter(ImageFilter.GaussianBlur(BLUR_RADIUS))
