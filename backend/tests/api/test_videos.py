"""Video analysis API tests (T-072; FR-019 ... FR-021)."""

import io

import cv2
import numpy as np
import pytest
from PIL import Image
from sqlalchemy import func, select

from app.core.config import settings
from app.models import VideoAnalysis, VideoBox, VideoFrame
from tests.fake_engine import FakeFaceEngine

WIDTH, HEIGHT = 160, 120
UPLOAD_URL = "/api/v1/video-analyses"


@pytest.fixture(autouse=True)
def one_fps(monkeypatch):
    """Keep the existing frame-count assertions on the 1 fps contract."""
    monkeypatch.setattr(settings, "video_sample_fps", 1)


def video_bytes(
    tmp_path,
    seconds: float = 2.0,
    fps: int = 10,
    width: int = WIDTH,
    height: int = HEIGHT,
    name: str = "clip.mp4",
) -> bytes:
    path = tmp_path / name
    writer = cv2.VideoWriter(
        str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height)
    )
    assert writer.isOpened()
    for _ in range(round(seconds * fps)):
        writer.write(np.full((height, width, 3), 120, np.uint8))
    writer.release()
    return path.read_bytes()


def png(size=(40, 40)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, "red").save(buffer, format="PNG")
    return buffer.getvalue()


def upload(
    client,
    data: bytes,
    name: str = "clip.mp4",
    category: str | None = None,
):
    form = {"category": category} if category is not None else None
    return client.post(
        UPLOAD_URL,
        files=[("video", (name, data, "video/mp4"))],
        data=form,
    )


def create_person_with_reference(
    client, name: str = "Ada Lovelace", category: str = "artist"
) -> dict:
    person = client.post(
        "/api/v1/persons", json={"name": name, "category": category}
    ).json()
    response = client.post(
        f"/api/v1/persons/{person['id']}/references",
        files=[("files", ("ada.png", png(), "image/png"))],
    )
    assert response.status_code == 200
    return person


def test_video_upload_returns_person_summary(api, tmp_path):
    person = create_person_with_reference(api.client)

    response = upload(api.client, video_bytes(tmp_path))

    assert response.status_code == 201
    body = response.json()
    assert body["frames_analyzed"] == 2
    assert body["sampled_fps"] == 1
    assert body["duration_ms"] == pytest.approx(2000, abs=100)
    assert body["model_name"] == "fake_engine"
    assert body["threshold_used"] == 0.40
    assert body["category_used"] is None
    assert body["width"] == WIDTH
    assert body["height"] == HEIGHT
    assert body["video_url"].startswith("/media/videos/")
    assert body["thumb_url"].startswith("/media/thumbs/va_")

    assert [frame["time_ms"] for frame in body["frames"]] == [0, 1000]
    for frame in body["frames"]:
        [box] = frame["boxes"]
        assert (box["x"], box["y"], box["w"], box["h"]) == (20, 0, 120, 120)
        assert box["person_id"] == person["id"]
        assert box["similarity"] == pytest.approx(1.0)

    [row] = body["people"]
    assert row["person"] == {
        "id": person["id"],
        "name": "Ada Lovelace",
        "category": "artist",
    }
    assert row["frames_seen"] == 2
    assert row["best_similarity"] == pytest.approx(1.0)
    assert row["first_seen_ms"] == 0
    assert row["last_seen_ms"] == 1000
    assert row["crop_url"].startswith("/media/thumbs/v_")

    for url in (body["video_url"], body["thumb_url"], row["crop_url"]):
        assert api.client.get(url).status_code == 200


def test_category_scope_restricts_matching(api, tmp_path):
    artist = create_person_with_reference(api.client, "Ada", "artist")
    player = create_person_with_reference(
        api.client, "Bea", "football_player"
    )

    unscoped = upload(api.client, video_bytes(tmp_path)).json()
    scoped_data = video_bytes(tmp_path)
    scoped = upload(
        api.client, scoped_data, category="football_player"
    ).json()

    assert unscoped["category_used"] is None
    assert unscoped["people"][0]["person"]["id"] == artist["id"]
    assert scoped["category_used"] == "football_player"
    assert scoped["people"][0]["person"]["id"] == player["id"]


def test_unknown_category_is_rejected(api, tmp_path):
    response = upload(api.client, video_bytes(tmp_path), category="missing")

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_detail_and_list_return_the_same_analysis(api, tmp_path):
    created = upload(api.client, video_bytes(tmp_path)).json()

    detail = api.client.get(f"{UPLOAD_URL}/{created['id']}")
    assert detail.status_code == 200
    assert detail.json()["people"] == created["people"]

    listing = api.client.get(UPLOAD_URL).json()
    assert listing["total"] == 1
    assert listing["items"][0]["id"] == created["id"]
    assert listing["items"][0]["duration_ms"] == created["duration_ms"]


def test_empty_gallery_reports_an_unknown_group(api, tmp_path):
    body = upload(api.client, video_bytes(tmp_path)).json()

    [row] = body["people"]
    assert row["person"] is None
    assert row["frames_seen"] == 2
    assert row["best_similarity"] is None
    assert row["crop_url"].startswith("/media/thumbs/v_")
    [box] = body["frames"][0]["boxes"]
    assert box["person_id"] is None
    assert box["similarity"] is None


def test_no_faces_still_saves_the_analysis(api_factory, tmp_path):
    with api_factory(lambda: FakeFaceEngine(faces=[])) as api:
        response = upload(api.client, video_bytes(tmp_path))

        assert response.status_code == 201
        body = response.json()
        assert body["frames_analyzed"] == 2
        assert body["people"] == []
        assert body["frames"] == [
            {"time_ms": 0, "boxes": []},
            {"time_ms": 1000, "boxes": []},
        ]
        assert api.client.get(body["thumb_url"]).status_code == 200


def test_default_sampling_uses_three_fps(api, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "video_sample_fps", 3)

    body = upload(api.client, video_bytes(tmp_path)).json()

    assert body["sampled_fps"] == 3
    assert body["frames_analyzed"] == 6
    assert [frame["time_ms"] for frame in body["frames"]] == [
        0,
        400,
        700,
        1000,
        1400,
        1700,
    ]


def test_boxes_use_original_video_pixels(api, tmp_path):
    body = upload(
        api.client,
        video_bytes(tmp_path, width=2000, height=500, name="wide.mp4"),
    ).json()

    assert body["width"] == 2000
    assert body["height"] == 500
    [box] = body["frames"][0]["boxes"]
    assert (box["x"], box["y"], box["w"], box["h"]) == (750, 0, 500, 500)


def test_too_long_video_is_rejected(api, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "max_video_seconds", 1)

    response = upload(api.client, video_bytes(tmp_path))

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VIDEO_TOO_LONG"
    assert _video_rows(api) == 0


def test_too_large_video_is_rejected(api, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "max_video_mb", 0)

    response = upload(api.client, video_bytes(tmp_path))

    assert response.status_code == 413
    assert response.json()["error"]["code"] == "FILE_TOO_LARGE"
    assert _video_rows(api) == 0


def test_undecodable_video_is_rejected(api):
    response = upload(api.client, b"definitely not a video")

    assert response.status_code == 415
    assert response.json()["error"]["code"] == "UNSUPPORTED_MEDIA"


def test_delete_removes_rows_and_files(api, tmp_path):
    created = upload(api.client, video_bytes(tmp_path)).json()

    response = api.client.delete(f"{UPLOAD_URL}/{created['id']}")

    assert response.status_code == 204
    assert api.client.get(f"{UPLOAD_URL}/{created['id']}").status_code == 404
    assert _video_rows(api) == 0
    with api.session_factory() as session:
        assert session.scalar(select(func.count(VideoFrame.id))) == 0
        assert session.scalar(select(func.count(VideoBox.id))) == 0
    storage = api.app.state.storage
    assert list(storage.root.rglob("*.mp4")) == []
    assert list(storage.root.rglob("thumbs/*.jpg")) == []


def test_deleting_the_person_keeps_the_video_row(api, tmp_path):
    person = create_person_with_reference(api.client)
    created = upload(api.client, video_bytes(tmp_path)).json()

    assert api.client.delete(f"/api/v1/persons/{person['id']}").status_code == 204

    detail = api.client.get(f"{UPLOAD_URL}/{created['id']}").json()
    [row] = detail["people"]
    assert row["person"] is None
    assert row["best_similarity"] == pytest.approx(1.0)
    for frame in detail["frames"]:
        [box] = frame["boxes"]
        assert box["person_id"] is None
        assert box["similarity"] == pytest.approx(1.0)


def test_old_analysis_without_frames_has_an_empty_overlay(api):
    with api.session_factory() as session:
        video = VideoAnalysis(
            video_path="videos/old.mp4",
            thumb_path="thumbs/old.jpg",
            original_filename="old.mp4",
            duration_ms=1000,
            sampled_fps=1,
            frames_analyzed=1,
            model_name="fake_engine",
            threshold_used=0.4,
            category_used=None,
            inference_ms=10,
        )
        session.add(video)
        session.commit()
        video_id = video.id

    body = api.client.get(f"{UPLOAD_URL}/{video_id}").json()
    assert body["width"] is None
    assert body["height"] is None
    assert body["frames"] == []


def _video_rows(api) -> int:
    with api.session_factory() as session:
        return session.scalar(select(func.count(VideoAnalysis.id)))
