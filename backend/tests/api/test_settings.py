"""Settings API tests (T-038; FR-018, E-12)."""

import io

from PIL import Image

from app.core.config import settings as app_settings


def png(size: tuple[int, int] = (40, 40)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, "red").save(buffer, format="PNG")
    return buffer.getvalue()


def analyze(client) -> dict:
    response = client.post(
        "/api/v1/analyses",
        files=[("image", ("photo.png", png(), "image/png"))],
    )
    assert response.status_code == 201
    return response.json()


def test_get_settings_returns_defaults(client):
    body = client.get("/api/v1/settings").json()

    assert body == {
        "match_threshold": 0.40,
        "max_upload_mb": app_settings.max_upload_mb,
        "max_faces": app_settings.max_faces,
    }


def test_put_settings_updates_threshold_and_persists(client):
    response = client.put(
        "/api/v1/settings", json={"match_threshold": 0.6}
    )

    assert response.status_code == 200
    assert response.json()["match_threshold"] == 0.6
    assert client.get("/api/v1/settings").json()["match_threshold"] == 0.6


def test_threshold_above_one_returns_422(client):
    response = client.put(
        "/api/v1/settings", json={"match_threshold": 1.5}
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert client.get("/api/v1/settings").json()["match_threshold"] == 0.40


def test_negative_threshold_returns_422(client):
    response = client.put(
        "/api/v1/settings", json={"match_threshold": -0.1}
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_new_analyses_use_the_new_threshold_and_old_ones_keep_their_value(
    client,
):
    old = analyze(client)
    assert old["threshold_used"] == 0.40

    client.put("/api/v1/settings", json={"match_threshold": 0.8})

    new = analyze(client)
    assert new["threshold_used"] == 0.8
    reloaded = client.get(f"/api/v1/analyses/{old['id']}").json()
    assert reloaded["threshold_used"] == 0.40
