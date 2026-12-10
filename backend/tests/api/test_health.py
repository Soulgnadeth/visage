"""Health endpoint tests (T-018; E-16)."""

from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import create_app
from tests.fake_engine import FakeFaceEngine


def test_health_reports_model_ready_after_startup():
    app = create_app(engine_factory=FakeFaceEngine)

    with TestClient(app) as client:
        response = client.get("/api/v1/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["model_ready"] is True
    assert body["model_name"] == "fake_engine"


def test_health_reports_not_ready_when_model_fails_to_load():
    def broken_factory():
        raise RuntimeError("model unavailable")

    app = create_app(engine_factory=broken_factory)

    with TestClient(app) as client:
        body = client.get("/api/v1/health").json()

    assert body["status"] == "ok"
    assert body["model_ready"] is False
    assert body["model_name"] == settings.model_name
