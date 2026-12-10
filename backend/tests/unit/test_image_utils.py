"""Tests for `app.utils.image_utils` (T-016)."""

import io

import pytest
from PIL import Image

from app.core.errors import ImageTooLargePixelsError, UnsupportedMediaError
from app.utils import image_utils


def png_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def jpeg_bytes(image: Image.Image, **save_kwargs) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", **save_kwargs)
    return buffer.getvalue()


def test_exif_rotation_is_applied():
    image = Image.new("RGB", (40, 20), "red")
    exif = Image.Exif()
    exif[274] = 6  # orientation: rotate 90° clockwise on display
    data = jpeg_bytes(image, exif=exif)

    decoded = image_utils.decode_image(data)

    assert decoded.size == (20, 40)
    assert decoded.mode == "RGB"


@pytest.mark.parametrize("mode", ["L", "RGBA", "P"])
def test_non_rgb_modes_are_converted_to_rgb(mode):
    decoded = image_utils.decode_image(png_bytes(Image.new(mode, (12, 8))))

    assert decoded.mode == "RGB"
    assert decoded.size == (12, 8)


def test_corrupted_file_is_rejected():
    with pytest.raises(UnsupportedMediaError):
        image_utils.decode_image(b"this is not an image")


def test_unsupported_format_is_rejected():
    buffer = io.BytesIO()
    Image.new("RGB", (5, 5)).save(buffer, format="GIF")

    with pytest.raises(UnsupportedMediaError):
        image_utils.decode_image(buffer.getvalue())


def test_too_many_pixels_are_rejected(monkeypatch):
    monkeypatch.setattr(image_utils, "MAX_PIXELS", 100)

    with pytest.raises(ImageTooLargePixelsError):
        image_utils.decode_image(png_bytes(Image.new("RGB", (20, 20))))


def test_resize_for_detection_downscales_and_returns_scale():
    image = Image.new("RGB", (3200, 1600))

    resized, scale = image_utils.resize_for_detection(image)

    assert resized.size == (1600, 800)
    assert scale == pytest.approx(0.5)


def test_resize_for_detection_keeps_small_images_unchanged():
    image = Image.new("RGB", (800, 600))

    resized, scale = image_utils.resize_for_detection(image)

    assert resized is image
    assert scale == 1.0


def test_crop_image_uses_pixel_box():
    image = Image.new("RGB", (100, 100), "white")
    image.paste("red", (20, 20, 60, 60))

    cropped = image_utils.crop_image(image, (20, 20, 60, 60))

    assert cropped.size == (40, 40)
    assert cropped.getpixel((0, 0)) == (255, 0, 0)


def test_make_thumbnail_scales_long_side():
    thumbnail = image_utils.make_thumbnail(Image.new("RGB", (640, 480)))

    assert thumbnail.size == (320, 240)
