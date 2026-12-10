"""Image decoding and preparation (T-016; E-08, E-09, E-10, AD-07).

`decode_image()` turns uploaded bytes into an upright RGB image, rejecting
corrupted files, unsupported formats and decompression-bomb dimensions.
`resize_for_detection()` produces the ≤ 1600 px copy used for inference and
the scale factor needed to map boxes back to original-image pixels.
"""

import io

from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.errors import ImageTooLargePixelsError, UnsupportedMediaError

MAX_PIXELS = 50_000_000
DETECT_LONG_SIDE = 1600
THUMB_LONG_SIDE = 320
SUPPORTED_FORMATS = ("JPEG", "PNG")

_BAD_FILE = "The file is not a valid JPEG or PNG image."


def decode_image(data: bytes) -> Image.Image:
    """Decode JPEG/PNG bytes into an upright RGB image.

    Applies EXIF rotation (E-08), converts any mode to RGB (E-09) and
    rejects corrupted files or images above `MAX_PIXELS` (E-10).
    """
    try:
        with Image.open(io.BytesIO(data)) as probe:
            probe.verify()
        image = Image.open(io.BytesIO(data))
        if image.format not in SUPPORTED_FORMATS:
            raise UnsupportedMediaError(_BAD_FILE)
        width, height = image.size
        if width * height > MAX_PIXELS:
            raise ImageTooLargePixelsError(
                f"The image is too large ({width}x{height} pixels; the "
                f"limit is {MAX_PIXELS // 1_000_000} megapixels)."
            )
        image.load()
    except Image.DecompressionBombError as exc:
        raise ImageTooLargePixelsError(
            "The image dimensions are too large to process."
        ) from exc
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError) as exc:
        raise UnsupportedMediaError(_BAD_FILE) from exc

    return ImageOps.exif_transpose(image).convert("RGB")


def resize_for_detection(
    image: Image.Image, long_side: int = DETECT_LONG_SIDE
) -> tuple[Image.Image, float]:
    """Downscale so the long side is at most `long_side` (AD-07).

    Returns the image used for detection and the scale factor applied;
    map detection boxes back by dividing their coordinates by the factor.
    """
    longest = max(image.width, image.height)
    if longest <= long_side:
        return image, 1.0
    scale = long_side / longest
    size = (
        max(1, round(image.width * scale)),
        max(1, round(image.height * scale)),
    )
    return image.resize(size, Image.Resampling.LANCZOS), scale


def crop_image(
    image: Image.Image, box: tuple[int, int, int, int]
) -> Image.Image:
    """Crop the box `(left, upper, right, lower)` in original-image pixels."""
    return image.crop(box)


def make_thumbnail(
    image: Image.Image, long_side: int = THUMB_LONG_SIDE
) -> Image.Image:
    """Copy the image scaled down so its long side is at most `long_side`."""
    thumbnail = image.copy()
    thumbnail.thumbnail((long_side, long_side), Image.Resampling.LANCZOS)
    return thumbnail
