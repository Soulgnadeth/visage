"""Tests for `app.services.storage_service` (T-017)."""

import pytest
from PIL import Image

from app.services.storage_service import StorageService


@pytest.fixture
def storage(tmp_path):
    return StorageService(tmp_path / "storage")


def make_image(size=(120, 90)) -> Image.Image:
    return Image.new("RGB", size, "blue")


def test_analysis_image_is_written_as_jpeg(storage):
    relative = storage.save_analysis_image(make_image())

    assert relative.startswith("uploads/")
    assert relative.endswith(".jpg")
    saved = storage.root / relative
    assert saved.is_file()
    with Image.open(saved) as image:
        assert image.format == "JPEG"
        assert image.size == (120, 90)


def test_server_generated_names_are_unique(storage):
    first = storage.save_analysis_image(make_image())
    second = storage.save_analysis_image(make_image())

    assert first != second


def test_reference_files_live_under_the_person_folder(storage):
    relative = storage.save_reference_image(7, make_image())

    assert relative.startswith("references/7/")
    assert (storage.root / relative).is_file()


def test_thumbnails_use_the_layout_prefixes(storage):
    assert storage.save_analysis_thumbnail(make_image()).startswith("thumbs/a_")
    assert storage.save_reference_thumbnail(make_image()).startswith("thumbs/r_")


def test_url_for_builds_media_url(storage):
    assert storage.url_for("uploads/x.jpg") == "/media/uploads/x.jpg"


def test_delete_removes_files(storage):
    first = storage.save_analysis_image(make_image())
    second = storage.save_analysis_thumbnail(make_image())

    storage.delete(first)
    storage.delete_many([second])

    assert not (storage.root / first).exists()
    assert not (storage.root / second).exists()


def test_delete_is_idempotent(storage):
    storage.delete("uploads/missing.jpg")


def test_delete_many_cleans_up_a_failed_transaction(storage):
    paths = [
        storage.save_analysis_image(make_image()),
        storage.save_analysis_thumbnail(make_image()),
        storage.save_reference_image(3, make_image()),
    ]

    storage.delete_many(paths)

    assert all(not (storage.root / path).exists() for path in paths)


def test_paths_outside_the_storage_folder_are_rejected(storage):
    with pytest.raises(ValueError):
        storage.delete("../escape.jpg")
