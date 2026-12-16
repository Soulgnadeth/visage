"""Camera session API tests (T-077; FR-022 ... FR-025)."""

import io
import time

import numpy as np
import pytest
from PIL import Image
from sqlalchemy import func, select

from app.core.config import settings
from app.models import CameraSession, SessionPerson, Setting
from app.services.camera_session_service import (
    CameraSessionManager,
    close_stale_sessions,
)
from tests.fake_engine import FakeFaceEngine


class FakeStream:
    def __init__(self, connected: bool = True, frame_id: int = 1):
        self.connected = connected
        self.frame_id = frame_id
        self.frame = np.zeros((32, 48, 3), dtype=np.uint8)
        self.started = False
        self.stopped = False
        self.dead = not connected
        self.overlays: list = []
        self.overlay_size: tuple[int, int] | None = None

    def set_overlays(self, overlays, frame_size) -> None:
        self.overlays = list(overlays)
        self.overlay_size = frame_size

    def clear_overlays(self) -> None:
        self.overlays = []
        self.overlay_size = None

    def start(self) -> None:
        self.started = True
        if not self.dead:
            self.connected = True
            self.stopped = False

    def stop(self) -> None:
        self.stopped = True
        self.connected = False

    def latest_frame(self):
        return self.frame_id, self.frame

    def latest_jpeg(self):
        return self.frame_id, b"\xff\xd8frame"


class FakePtz:
    def __init__(self) -> None:
        self.calls: list[tuple] = []
        self.closed = False

    def ptz(self, direction, action, speed) -> None:
        self.calls.append((direction, action, speed))

    def stop(self) -> None:
        self.calls.append(("stop",))

    def close(self) -> None:
        self.closed = True


@pytest.fixture
def camera_api(api_factory, monkeypatch):
    monkeypatch.setattr(settings, "camera_ip", "10.0.0.5")
    monkeypatch.setattr(settings, "camera_user", "admin")
    monkeypatch.setattr(settings, "camera_password", "secret")
    monkeypatch.setattr(settings, "camera_detect_interval_seconds", 0.01)
    stream = FakeStream()
    ptz = FakePtz()
    urls: list[str] = []
    sources: list[str | int] = []

    def stream_factory(source: str | int) -> FakeStream:
        sources.append(source)
        if isinstance(source, str):
            urls.append(source)
        return stream

    manager = CameraSessionManager(
        stream_factory=stream_factory,
        ptz_factory=lambda *args: ptz,
        connect_timeout=0.2,
    )
    with api_factory(FakeFaceEngine, camera_manager=manager) as context:
        context.stream = stream
        context.ptz = ptz
        context.urls = urls
        context.sources = sources
        yield context


def png(size: tuple[int, int] = (40, 30)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, "red").save(buffer, format="PNG")
    return buffer.getvalue()


def add_person(client, name: str = "Ada", category: str = "artist"):
    person = client.post(
        "/api/v1/persons", json={"name": name, "category": category}
    ).json()
    response = client.post(
        f"/api/v1/persons/{person['id']}/references",
        files=[("files", ("ada.png", png(), "image/png"))],
    )
    assert response.status_code == 200
    return person


def start_session(client, payload: dict | None = None) -> dict:
    response = client.post("/api/v1/camera/sessions", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def session_body(client, session_id: int) -> dict:
    response = client.get(f"/api/v1/camera/sessions/{session_id}")
    assert response.status_code == 200
    return response.json()


def wait_until(predicate, timeout: float = 2.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        value = predicate()
        if value:
            return value
        time.sleep(0.02)
    raise AssertionError("condition not met in time")


def wait_for_people(client, session_id: int) -> dict:
    def predicate():
        body = session_body(client, session_id)
        return body if body["people"] else None

    return wait_until(predicate)


def wait_for_unknown(client) -> dict:
    def predicate():
        body = client.get("/api/v1/camera/status").json()
        return body if body and body["unknown_sightings"] >= 1 else None

    return wait_until(predicate)


def test_start_recognizes_person_once_and_stops(camera_api):
    client = camera_api.client
    person = add_person(client)
    session = start_session(client)
    assert session["status"] == "active"
    assert session["source"] == "reolink"
    assert session["connected"] is True
    assert session["people"] == []

    body = wait_for_people(client, session["id"])
    row = body["people"][0]
    assert row["person_id"] == person["id"]
    assert row["name"] == "Ada"
    assert row["best_similarity"] == pytest.approx(1.0)
    [overlay] = camera_api.stream.overlays
    assert overlay.label == "Ada · 100%"
    assert overlay.known is True
    assert (overlay.x, overlay.y, overlay.w, overlay.h) == (8, 0, 32, 32)
    assert camera_api.stream.overlay_size == (48, 32)

    time.sleep(0.1)
    body = session_body(client, session["id"])
    assert len(body["people"]) == 1
    later = body["people"][0]
    assert later["sightings"] == 1
    assert later["first_seen"] == later["last_seen"]
    assert later["last_seen"] == row["last_seen"]
    assert later["best_similarity"] == pytest.approx(1.0)
    assert later["crop_url"] == row["crop_url"]
    assert later["frame_url"] == row["frame_url"]
    [overlay] = camera_api.stream.overlays
    assert overlay.label == "Ada · 100%"

    stopped = client.post(
        f"/api/v1/camera/sessions/{session['id']}/stop"
    )
    assert stopped.status_code == 200
    assert stopped.json()["status"] == "stopped"
    assert stopped.json()["ended_at"] is not None
    assert camera_api.stream.stopped is True
    assert ("stop",) in camera_api.ptz.calls
    assert camera_api.ptz.closed is True
    assert client.get("/api/v1/camera/status").json() is None


def test_category_scope_restricts_and_survives_continue(camera_api):
    client = camera_api.client
    add_person(client, "Ada", "artist")
    player = add_person(client, "Bea", "football_player")

    session = start_session(client, {"category": "football_player"})
    assert session["category_used"] == "football_player"

    body = wait_for_people(client, session["id"])
    assert [row["person_id"] for row in body["people"]] == [player["id"]]

    history = client.get("/api/v1/camera/sessions").json()
    assert history["items"][0]["category_used"] == "football_player"

    stopped = client.post(
        f"/api/v1/camera/sessions/{session['id']}/stop"
    )
    assert stopped.status_code == 200
    continued = client.post(
        f"/api/v1/camera/sessions/{session['id']}/continue"
    )
    assert continued.status_code == 200
    assert continued.json()["category_used"] == "football_player"

    body = wait_for_people(client, session["id"])
    assert [row["person_id"] for row in body["people"]] == [player["id"]]


def test_unknown_category_is_rejected(camera_api):
    response = camera_api.client.post(
        "/api/v1/camera/sessions", json={"category": "missing"}
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert camera_api.stream.started is False
    assert camera_api.client.get("/api/v1/camera/status").json() is None


def test_unknown_faces_are_not_stored(camera_api):
    client = camera_api.client
    session = start_session(client)

    body = wait_for_unknown(client)
    assert body["people"] == []
    [overlay] = camera_api.stream.overlays
    assert overlay.label == "ບໍ່ຮູ້ຈັກ"
    assert overlay.known is False
    client.post(f"/api/v1/camera/sessions/{session['id']}/stop")


def test_second_session_is_rejected(camera_api):
    start_session(camera_api.client)
    response = camera_api.client.post("/api/v1/camera/sessions")
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "SESSION_ACTIVE"


def test_start_fails_without_camera_configuration(camera_api, monkeypatch):
    monkeypatch.setattr(settings, "camera_ip", "")
    response = camera_api.client.post("/api/v1/camera/sessions")
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "CAMERA_UNAVAILABLE"
    assert camera_api.stream.started is False


def test_start_fails_when_no_frames_arrive(camera_api):
    camera_api.stream.dead = True
    camera_api.stream.connected = False
    camera_api.stream.frame_id = 0
    response = camera_api.client.post("/api/v1/camera/sessions")
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "CAMERA_UNAVAILABLE"
    assert camera_api.stream.stopped is True


def test_stream_requires_active_session(camera_api):
    response = camera_api.client.get("/api/v1/camera/stream")
    assert response.status_code == 404


def test_stream_serves_mjpeg_frames(camera_api):
    client = camera_api.client
    start_session(client)
    with client.stream("GET", "/api/v1/camera/stream") as response:
        assert response.status_code == 200
        content_type = response.headers["content-type"]
        assert content_type.startswith("multipart/x-mixed-replace")
        chunk = next(response.iter_bytes())
        assert b"--frame" in chunk
        assert b"Content-Type: image/jpeg" in chunk


def test_ptz_requires_session_and_calls_client(camera_api):
    client = camera_api.client
    assert (
        client.post(
            "/api/v1/camera/ptz",
            json={"direction": "right", "action": "start"},
        ).status_code
        == 404
    )
    session = start_session(client)
    response = client.post(
        "/api/v1/camera/ptz",
        json={"direction": "right", "action": "start", "speed": 0.5},
    )
    assert response.status_code == 204
    assert camera_api.ptz.calls[-1] == ("right", "start", 0.5)
    response = client.post(
        "/api/v1/camera/ptz",
        json={"direction": "right", "action": "stop"},
    )
    assert response.status_code == 204
    assert camera_api.ptz.calls[-1] == ("right", "stop", 0.6)
    client.post(f"/api/v1/camera/sessions/{session['id']}/stop")


def test_unknown_session_returns_404(camera_api):
    client = camera_api.client
    assert client.get("/api/v1/camera/sessions/999").status_code == 404
    assert (
        client.post("/api/v1/camera/sessions/999/stop").status_code
        == 404
    )


def test_person_delete_keeps_name_snapshot(camera_api):
    client = camera_api.client
    person = add_person(client)
    session = start_session(client)
    wait_for_people(client, session["id"])
    assert client.delete(f"/api/v1/persons/{person['id']}").status_code == 204
    body = session_body(client, session["id"])
    assert body["people"][0]["person_id"] is None
    assert body["people"][0]["name"] == "Ada"
    client.post(f"/api/v1/camera/sessions/{session['id']}/stop")


def test_close_stale_sessions_marks_them_stopped(api):
    with api.session_factory() as db:
        row = CameraSession(status="active")
        db.add(row)
        db.commit()
        row_id = row.id
    assert close_stale_sessions(api.session_factory) == 1
    with api.session_factory() as db:
        row = db.get(CameraSession, row_id)
        assert row.status == "stopped"
        assert row.ended_at is not None


def test_session_name_history_and_csv(camera_api):
    client = camera_api.client
    add_person(client)
    response = client.post(
        "/api/v1/camera/sessions", json={"name": "Entrance"}
    )
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Entrance"
    session_id = body["id"]
    wait_for_people(client, session_id)
    client.post(f"/api/v1/camera/sessions/{session_id}/stop")

    history = client.get("/api/v1/camera/sessions").json()
    assert history["total"] == 1
    item = history["items"][0]
    assert item["id"] == session_id
    assert item["name"] == "Entrance"
    assert item["status"] == "stopped"
    assert item["people_count"] == 1

    csv_response = client.get(
        f"/api/v1/camera/sessions/{session_id}/export.csv"
    )
    assert csv_response.status_code == 200
    assert csv_response.headers["content-type"].startswith("text/csv")
    assert csv_response.content.startswith(b"\xef\xbb\xbf")
    text = csv_response.content.decode("utf-8-sig")
    lines = text.splitlines()
    assert lines[0] == (
        "session_name,started_at,ended_at,person,first_seen,"
        "last_seen,sightings,best_similarity"
    )
    assert "Entrance" in text
    assert "Ada" in text
    assert "Unknown" not in text


def test_blank_name_uses_automatic_name(camera_api):
    client = camera_api.client
    session = client.post(
        "/api/v1/camera/sessions", json={"name": "   "}
    ).json()
    assert session["name"] == f"Session #{session['id']}"
    client.post(f"/api/v1/camera/sessions/{session['id']}/stop")


def test_session_name_too_long_is_rejected(camera_api):
    response = camera_api.client.post(
        "/api/v1/camera/sessions", json={"name": "x" * 101}
    )
    assert response.status_code == 422


def test_continue_reopens_the_same_session(camera_api):
    client = camera_api.client
    add_person(client)
    session = client.post(
        "/api/v1/camera/sessions", json={"name": "Gate"}
    ).json()
    session_id = session["id"]
    before = wait_for_people(client, session_id)["people"][0]
    client.post(f"/api/v1/camera/sessions/{session_id}/stop")

    continued = client.post(
        f"/api/v1/camera/sessions/{session_id}/continue"
    )
    assert continued.status_code == 200
    payload = continued.json()
    assert payload["id"] == session_id
    assert payload["name"] == "Gate"
    assert payload["status"] == "active"
    assert payload["ended_at"] is None
    assert payload["started_at"] == session["started_at"]

    time.sleep(0.2)
    after = session_body(client, session_id)
    assert len(after["people"]) == 1
    row = after["people"][0]
    assert row["first_seen"] == before["first_seen"]
    assert row["last_seen"] == before["last_seen"]
    assert row["sightings"] == before["sightings"] == 1
    assert row["crop_url"] == before["crop_url"]
    assert row["frame_url"] == before["frame_url"]

    conflict = client.post(
        f"/api/v1/camera/sessions/{session_id}/continue"
    )
    assert conflict.status_code == 409
    assert conflict.json()["error"]["code"] == "SESSION_ACTIVE"
    client.post(f"/api/v1/camera/sessions/{session_id}/stop")


def test_continue_and_csv_unknown_session_return_404(camera_api):
    client = camera_api.client
    assert (
        client.post("/api/v1/camera/sessions/999/continue").status_code
        == 404
    )
    assert (
        client.get(
            "/api/v1/camera/sessions/999/export.csv"
        ).status_code
        == 404
    )


def test_history_is_empty_initially(camera_api):
    body = camera_api.client.get("/api/v1/camera/sessions").json()
    assert body == {
        "items": [],
        "total": 0,
        "page": 1,
        "page_size": 20,
    }


def test_camera_config_is_public_and_write_only(camera_api):
    client = camera_api.client
    body = client.get("/api/v1/camera/config").json()
    assert body == {
        "ip": "10.0.0.5",
        "user": "admin",
        "password_set": True,
    }

    response = client.put(
        "/api/v1/camera/config",
        json={
            "ip": "10.0.0.9",
            "user": "operator",
            "password": "new-secret",
        },
    )
    assert response.status_code == 200
    assert response.json() == {
        "ip": "10.0.0.9",
        "user": "operator",
        "password_set": True,
    }
    with camera_api.session_factory() as db:
        assert db.get(Setting, "camera_password").value == "new-secret"


def test_blank_password_keeps_the_existing_one(camera_api):
    client = camera_api.client
    client.put(
        "/api/v1/camera/config",
        json={"ip": "10.0.0.9", "user": "admin", "password": "first"},
    )
    response = client.put(
        "/api/v1/camera/config",
        json={"ip": "10.0.0.9", "user": "admin", "password": ""},
    )
    assert response.status_code == 200
    with camera_api.session_factory() as db:
        assert db.get(Setting, "camera_password").value == "first"


def test_camera_config_rejects_blank_ip(camera_api):
    response = camera_api.client.put(
        "/api/v1/camera/config",
        json={"ip": "   ", "user": "admin"},
    )
    assert response.status_code == 422


def test_camera_config_conflicts_with_active_session(camera_api):
    client = camera_api.client
    session = start_session(client)
    response = client.put(
        "/api/v1/camera/config",
        json={"ip": "10.0.0.9", "user": "operator"},
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "SESSION_ACTIVE"
    client.post(f"/api/v1/camera/sessions/{session['id']}/stop")


def test_start_uses_saved_camera_config(camera_api):
    client = camera_api.client
    client.put(
        "/api/v1/camera/config",
        json={
            "ip": "10.1.2.3",
            "user": "camuser",
            "password": "pw",
        },
    )
    session = start_session(client)
    assert session["status"] == "active"
    assert camera_api.urls
    url = camera_api.urls[-1]
    assert "10.1.2.3" in url
    assert "camuser" in url
    client.post(f"/api/v1/camera/sessions/{session['id']}/stop")


def test_webcam_session_needs_no_reolink_config_and_has_no_ptz(
    camera_api, monkeypatch
):
    monkeypatch.setattr(settings, "camera_ip", "")
    monkeypatch.setattr(settings, "camera_user", "")
    monkeypatch.setattr(settings, "camera_password", "")
    monkeypatch.setattr(settings, "webcam_index", 2)
    client = camera_api.client
    add_person(client)

    session = start_session(client, {"source": "webcam", "name": "Desk"})
    assert session["source"] == "webcam"
    assert session["connected"] is True
    assert camera_api.sources[-1] == 2
    assert camera_api.urls == []

    wait_for_people(client, session["id"])
    ptz = client.post(
        "/api/v1/camera/ptz",
        json={"direction": "left", "action": "start"},
    )
    assert ptz.status_code == 400
    assert ptz.json()["error"]["code"] == "BAD_REQUEST"
    assert camera_api.ptz.calls == []

    stopped = client.post(
        f"/api/v1/camera/sessions/{session['id']}/stop"
    )
    assert stopped.status_code == 200
    assert stopped.json()["source"] == "webcam"
    assert stopped.json()["status"] == "stopped"
    assert camera_api.stream.stopped is True

    history = client.get("/api/v1/camera/sessions").json()
    assert history["items"][0]["source"] == "webcam"

    continued = client.post(
        f"/api/v1/camera/sessions/{session['id']}/continue"
    )
    assert continued.status_code == 200
    assert continued.json()["source"] == "webcam"
    assert camera_api.sources[-1] == 2
    assert camera_api.urls == []
    client.post(f"/api/v1/camera/sessions/{session['id']}/stop")


def test_invalid_source_is_rejected(camera_api):
    response = camera_api.client.post(
        "/api/v1/camera/sessions", json={"source": "other"}
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert camera_api.stream.started is False
    assert camera_api.client.get("/api/v1/camera/status").json() is None


def test_webcam_without_frames_is_unavailable(camera_api):
    camera_api.stream.dead = True
    camera_api.stream.connected = False
    camera_api.stream.frame_id = 0
    response = camera_api.client.post(
        "/api/v1/camera/sessions", json={"source": "webcam"}
    )
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "CAMERA_UNAVAILABLE"
    assert camera_api.stream.stopped is True


def test_delete_stopped_session_removes_its_people(camera_api):
    client = camera_api.client
    person = add_person(client)
    session = start_session(client)
    wait_for_people(client, session["id"])
    client.post(f"/api/v1/camera/sessions/{session['id']}/stop")

    response = client.delete(f"/api/v1/camera/sessions/{session['id']}")
    assert response.status_code == 204
    assert (
        client.get(f"/api/v1/camera/sessions/{session['id']}").status_code
        == 404
    )
    assert client.get("/api/v1/camera/sessions").json()["total"] == 0
    with camera_api.session_factory() as db:
        count = db.scalar(
            select(func.count())
            .select_from(SessionPerson)
            .where(SessionPerson.session_id == session["id"])
        )
        assert count == 0
    assert (
        client.get(f"/api/v1/persons/{person['id']}").status_code == 200
    )


def test_delete_active_session_is_rejected(camera_api):
    client = camera_api.client
    session = start_session(client)
    response = client.delete(f"/api/v1/camera/sessions/{session['id']}")
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "SESSION_ACTIVE"
    client.post(f"/api/v1/camera/sessions/{session['id']}/stop")
    assert (
        client.delete(
            f"/api/v1/camera/sessions/{session['id']}"
        ).status_code
        == 204
    )


def test_delete_unknown_session_returns_404(camera_api):
    assert (
        camera_api.client.delete(
            "/api/v1/camera/sessions/999"
        ).status_code
        == 404
    )


def test_crop_and_frame_are_saved_once_and_removed_with_the_session(
    camera_api,
):
    client = camera_api.client
    person = add_person(client)
    session = start_session(client)
    body = wait_for_people(client, session["id"])
    row = body["people"][0]
    assert row["crop_url"] is not None
    assert row["crop_url"].startswith("/media/sessions/")
    assert row["frame_url"] is not None
    assert row["frame_url"].startswith("/media/sessions/")

    for url in (row["crop_url"], row["frame_url"]):
        image = client.get(url)
        assert image.status_code == 200
        assert image.headers["content-type"].startswith("image/jpeg")

    folder = (
        camera_api.app.state.storage.root
        / "sessions"
        / str(session["id"])
    )
    time.sleep(0.1)
    assert len(list(folder.glob("*.jpg"))) == 2

    client.post(f"/api/v1/camera/sessions/{session['id']}/stop")
    assert client.delete(f"/api/v1/persons/{person['id']}").status_code == 204
    detail = session_body(client, session["id"])
    assert detail["people"][0]["crop_url"] == row["crop_url"]
    assert detail["people"][0]["frame_url"] == row["frame_url"]
    assert client.get(row["crop_url"]).status_code == 200
    assert client.get(row["frame_url"]).status_code == 200

    assert (
        client.delete(
            f"/api/v1/camera/sessions/{session['id']}"
        ).status_code
        == 204
    )
    assert client.get(row["crop_url"]).status_code == 404
    assert client.get(row["frame_url"]).status_code == 404
    assert not list(folder.glob("*.jpg"))


def jpeg(size: tuple[int, int] = (48, 32), color: str = "red") -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, color).save(buffer, format="JPEG")
    return buffer.getvalue()


def post_frame(client, session_id: int, data: bytes | None = None):
    return client.post(
        f"/api/v1/camera/sessions/{session_id}/frame",
        files={
            "frame": (
                "frame.jpg",
                data if data is not None else jpeg(),
                "image/jpeg",
            )
        },
    )


def test_browser_session_uses_posted_frames_and_has_no_ptz(
    camera_api, monkeypatch
):
    monkeypatch.setattr(settings, "camera_ip", "")
    monkeypatch.setattr(settings, "camera_user", "")
    monkeypatch.setattr(settings, "camera_password", "")
    client = camera_api.client
    person = add_person(client)
    session = start_session(
        client, {"source": "browser", "name": "Laptop"}
    )
    assert session["source"] == "browser"
    assert session["status"] == "active"
    assert session["connected"] is True
    assert camera_api.sources == []

    response = post_frame(client, session["id"])
    assert response.status_code == 200, response.text
    frame = response.json()
    assert frame["width"] == 48
    assert frame["height"] == 32
    [box] = frame["boxes"]
    assert box == {
        "x": 8,
        "y": 0,
        "w": 32,
        "h": 32,
        "label": "Ada · 100%",
        "known": True,
    }

    body = session_body(client, session["id"])
    assert len(body["people"]) == 1
    row = body["people"][0]
    assert row["person_id"] == person["id"]
    assert row["sightings"] == 1
    assert row["crop_url"] is not None
    assert row["frame_url"] is not None
    assert client.get(row["crop_url"]).status_code == 200
    assert client.get(row["frame_url"]).status_code == 200

    again = post_frame(client, session["id"])
    assert again.status_code == 200
    assert again.json()["boxes"][0]["label"] == "Ada · 100%"
    later = session_body(client, session["id"])
    assert later["people"][0]["crop_url"] == row["crop_url"]
    assert later["people"][0]["sightings"] == 1

    ptz = client.post(
        "/api/v1/camera/ptz",
        json={"direction": "left", "action": "start"},
    )
    assert ptz.status_code == 400
    assert ptz.json()["error"]["code"] == "BAD_REQUEST"

    stopped = client.post(
        f"/api/v1/camera/sessions/{session['id']}/stop"
    )
    assert stopped.status_code == 200
    assert stopped.json()["status"] == "stopped"
    rejected = post_frame(client, session["id"])
    assert rejected.status_code == 400

    continued = client.post(
        f"/api/v1/camera/sessions/{session['id']}/continue"
    )
    assert continued.status_code == 200
    assert continued.json()["status"] == "active"
    assert continued.json()["source"] == "browser"
    assert camera_api.sources == []
    resumed = post_frame(client, session["id"])
    assert resumed.status_code == 200
    assert resumed.json()["boxes"][0]["label"] == "Ada · 100%"
    client.post(f"/api/v1/camera/sessions/{session['id']}/stop")


def test_browser_unknown_frame_is_not_stored(api):
    client = api.client
    session = start_session(client, {"source": "browser"})
    response = post_frame(client, session["id"])
    assert response.status_code == 200
    [box] = response.json()["boxes"]
    assert box["known"] is False
    assert box["label"] == "ບໍ່ຮູ້ຈັກ"
    body = session_body(client, session["id"])
    assert body["people"] == []
    assert body["unknown_current"] == 1
    assert body["unknown_sightings"] == 1
    client.post(f"/api/v1/camera/sessions/{session['id']}/stop")
