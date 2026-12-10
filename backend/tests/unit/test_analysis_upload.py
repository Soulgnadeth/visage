"""Upload validation tests (T-028; FR-002, E-10)."""

import io
from types import SimpleNamespace

import pytest
from PIL import Image

from app.core.errors import (
    FileTooLargeError,
    ImageTooLargePixelsError,
    UnsupportedMediaError,
)
from app.services import analysis_service
from app.utils import image_utils


def png(size=(20, 20)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size).save(buffer, format="PNG")
    return buffer.getvalue()


def test_valid_png_is_decoded():
    image = analysis_service.decode_upload(png())

    assert image.mode == "RGB"
    assert image.size == (20, 20)


def test_valid_jpeg_is_decoded():
    buffer = io.BytesIO()
    Image.new("RGB", (30, 20)).save(buffer, format="JPEG")

    image = analysis_service.decode_upload(buffer.getvalue())

    assert image.size == (30, 20)


def test_too_many_bytes_is_file_too_large(monkeypatch):
    monkeypatch.setattr(
        analysis_service, "settings", SimpleNamespace(max_upload_mb=0)
    )

    with pytest.raises(FileTooLargeError) as error:
        analysis_service.decode_upload(png())

    assert error.value.code == "FILE_TOO_LARGE"
    assert error.value.status_code == 413


def test_wrong_type_is_unsupported_media():
    buffer = io.BytesIO()
    Image.new("RGB", (5, 5)).save(buffer, format="GIF")

    with pytest.raises(UnsupportedMediaError) as error:
        analysis_service.decode_upload(buffer.getvalue())

    assert error.value.code == "UNSUPPORTED_MEDIA"
    assert error.value.status_code == 415


def test_corrupted_file_is_unsupported_media():
    with pytest.raises(UnsupportedMediaError) as error:
        analysis_service.decode_upload(b"this is not an image")

    assert error.value.code == "UNSUPPORTED_MEDIA"


def test_pixel_cap_is_enforced(monkeypatch):
    monkeypatch.setattr(image_utils, "MAX_PIXELS", 100)

    with pytest.raises(ImageTooLargePixelsError) as error:
        analysis_service.decode_upload(png((20, 20)))

    assert error.value.code == "IMAGE_TOO_LARGE_PIXELS"
    assert error.value.status_code == 422
