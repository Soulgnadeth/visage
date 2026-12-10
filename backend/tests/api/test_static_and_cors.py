"""CORS and `/media` static mount tests (T-019; NFR-006, AD-12)."""

from fastapi.testclient import TestClient
from PIL import Image

from app.core.config import settings
from app.main import create_app
from app.services.storage_service import StorageService
from tests.fake_engine import FakeFaceEngine


def test_media_mount_serves_a_stored_image(tmp_path):
    storage_dir = tmp_path / "storage"
    storage = StorageService(storage_dir)
    relative = storage.save_analysis_image(Image.new("RGB", (8, 8), "red"))
    app = create_app(
        engine_factory=FakeFaceEngine, storage_dir=storage_dir
    )

    with TestClient(app) as client:
        response = client.get(f"/media/{relative}")

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"
    assert response.content == (storage_dir / relative).read_bytes()


def test_cors_allows_the_frontend_origin(tmp_path):
    app = create_app(engine_factory=FakeFaceEngine, storage_dir=tmp_path / "s")

    with TestClient(app) as client:
        response = client.get(
            "/api/v1/health", headers={"Origin": settings.cors_origin}
        )

    assert (
        response.headers["access-control-allow-origin"]
        == settings.cors_origin
    )


def test_cors_rejects_other_origins(tmp_path):
    app = create_app(engine_factory=FakeFaceEngine, storage_dir=tmp_path / "s")

    with TestClient(app) as client:
        response = client.get(
            "/api/v1/health", headers={"Origin": "http://evil.example"}
        )

    assert "access-control-allow-origin" not in response.headers


def test_cors_preflight_from_the_frontend_origin(tmp_path):
    app = create_app(engine_factory=FakeFaceEngine, storage_dir=tmp_path / "s")

    with TestClient(app) as client:
        response = client.options(
            "/api/v1/health",
            headers={
                "Origin": settings.cors_origin,
                "Access-Control-Request-Method": "GET",
            },
        )

    assert response.status_code == 200
    assert (
        response.headers["access-control-allow-origin"]
        == settings.cors_origin
    )
