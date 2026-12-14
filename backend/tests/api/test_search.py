"""History search tests (T-118; FR-046, AD-33)."""

import io
from datetime import UTC, datetime

import cv2
import numpy as np
from PIL import Image

from app.models import CameraSession


def png() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (40, 40), "red").save(buffer, format="PNG")
    return buffer.getvalue()


def upload_image(client, name: str):
    response = client.post(
        "/api/v1/analyses",
        files=[("image", (name, png(), "image/png"))],
    )
    assert response.status_code == 201, response.text


def video_bytes(tmp_path) -> bytes:
    path = tmp_path / "clip.mp4"
    writer = cv2.VideoWriter(
        str(path), cv2.VideoWriter_fourcc(*"mp4v"), 10, (160, 120)
    )
    assert writer.isOpened()
    for _ in range(10):
        writer.write(np.full((120, 160, 3), 120, np.uint8))
    writer.release()
    return path.read_bytes()


def upload_video(client, tmp_path, name: str):
    response = client.post(
        "/api/v1/video-analyses",
        files=[("video", (name, video_bytes(tmp_path), "video/mp4"))],
    )
    assert response.status_code == 201, response.text


def analysis_results(client, query: str) -> tuple[list[str], int]:
    response = client.get("/api/v1/analyses", params={"query": query})
    assert response.status_code == 200
    body = response.json()
    return [item["original_filename"] for item in body["items"]], body["total"]


def test_analysis_search_is_case_insensitive_substring_and_literal(api):
    client = api.client
    for name in (
        "Alpha Party.png",
        "beta group.png",
        "gamma 100%.png",
        "under_score.png",
    ):
        upload_image(client, name)

    assert analysis_results(client, "ALPHA") == (["Alpha Party.png"], 1)
    assert analysis_results(client, "  party  ") == (
        ["Alpha Party.png"],
        1,
    )
    assert analysis_results(client, "%") == (["gamma 100%.png"], 1)
    assert analysis_results(client, "_") == (["under_score.png"], 1)
    assert analysis_results(client, "zzz") == ([], 0)
    _, total = analysis_results(client, "")
    assert total == 4
    _, total = analysis_results(client, "   ")
    assert total == 4


def test_analysis_search_keeps_pagination_and_validates_length(api):
    client = api.client
    upload_image(client, "shared one.png")
    upload_image(client, "shared two.png")
    upload_image(client, "unrelated.png")

    first = client.get(
        "/api/v1/analyses",
        params={"query": "shared", "page": 1, "page_size": 1},
    ).json()
    second = client.get(
        "/api/v1/analyses",
        params={"query": "shared", "page": 2, "page_size": 1},
    ).json()
    assert first["total"] == 2
    assert second["total"] == 2
    assert len(first["items"]) == 1
    assert len(second["items"]) == 1
    assert first["items"][0]["id"] != second["items"][0]["id"]

    too_long = client.get(
        "/api/v1/analyses", params={"query": "x" * 101}
    )
    assert too_long.status_code == 422
    assert too_long.json()["error"]["code"] == "VALIDATION_ERROR"


def test_video_search_matches_filename_and_escapes_wildcards(
    api, tmp_path
):
    client = api.client
    upload_video(client, tmp_path, "Report Clip.mp4")
    upload_video(client, tmp_path, "other 100%_.mp4")

    def results(query: str) -> tuple[list[str], int]:
        body = client.get(
            "/api/v1/video-analyses", params={"query": query}
        ).json()
        return (
            [item["original_filename"] for item in body["items"]],
            body["total"],
        )

    assert results("REPORT") == (["Report Clip.mp4"], 1)
    assert results("%") == (["other 100%_.mp4"], 1)
    assert results("_") == (["other 100%_.mp4"], 1)
    assert results("zzz") == ([], 0)
    assert results("   ")[1] == 2


def test_camera_search_matches_session_name(api):
    with api.session_factory() as session:
        now = datetime(2026, 12, 14, 10, 0, 0, tzinfo=UTC)
        session.add_all(
            [
                CameraSession(
                    name="Entrance Gate",
                    status="stopped",
                    started_at=now,
                    ended_at=now,
                ),
                CameraSession(
                    name="Back Yard",
                    status="stopped",
                    started_at=now,
                    ended_at=now,
                ),
                CameraSession(
                    name="100% Door",
                    status="stopped",
                    started_at=now,
                    ended_at=now,
                ),
            ]
        )
        session.commit()

    def results(query: str) -> tuple[list[str], int]:
        body = api.client.get(
            "/api/v1/camera/sessions", params={"query": query}
        ).json()
        return ([item["name"] for item in body["items"]], body["total"])

    assert results("entrance") == (["Entrance Gate"], 1)
    assert results("GATE") == (["Entrance Gate"], 1)
    assert results("%") == (["100% Door"], 1)
    assert results("zzz") == ([], 0)
    assert results("   ")[1] == 3
