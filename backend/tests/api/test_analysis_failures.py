"""Failure handling tests (T-032; NFR-010, E-17)."""

import io

from PIL import Image

from app.models import Analysis, Face
from app.services.face_engine import FaceEngine


def png(size: tuple[int, int] = (30, 30)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, "red").save(buffer, format="PNG")
    return buffer.getvalue()


def analyze(client, filename: str = "photo.png"):
    return client.post(
        "/api/v1/analyses",
        files=[("image", (filename, png(), "image/png"))],
    )


def stored_files(api) -> list:
    root = api.app.state.storage.root
    return [path for path in root.rglob("*") if path.is_file()]


def assert_no_rows(api) -> None:
    with api.session_factory() as session:
        assert session.query(Analysis).count() == 0
        assert session.query(Face).count() == 0


class BrokenEngine(FaceEngine):
    model_name = "broken"

    def detect_and_embed(self, image):
        raise RuntimeError("engine exploded")


def test_engine_failure_leaves_no_rows_or_files(api_factory):
    with api_factory(BrokenEngine) as api:
        response = analyze(api.client)

        assert response.status_code == 500
        assert response.json()["error"]["code"] == "INTERNAL_ERROR"
        assert_no_rows(api)
        assert stored_files(api) == []


def test_db_failure_rolls_back_and_removes_files(api, monkeypatch):
    def boom(self):
        raise RuntimeError("database unavailable")

    monkeypatch.setattr("sqlalchemy.orm.Session.commit", boom)

    response = analyze(api.client)

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "INTERNAL_ERROR"
    assert_no_rows(api)
    assert stored_files(api) == []


def test_disk_failure_removes_the_partial_image(api, monkeypatch):
    storage = api.app.state.storage

    def boom(image):
        raise OSError("disk full")

    monkeypatch.setattr(storage, "save_analysis_thumbnail", boom)

    response = analyze(api.client)

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "INTERNAL_ERROR"
    assert_no_rows(api)
    assert stored_files(api) == []
