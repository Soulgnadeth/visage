"""Phase 24 exit: bounding boxes in video and live camera (T-114).

Video: enrolls a temporary person from a frame of the local demo clip,
analyzes the clip with the real `buffalo_s` engine and checks stored
boxes (counts, times, bounds, matched ids), person-delete NULLing and
delete cleanup. Camera: enrolls a temporary person from the webcam,
runs a real `webcam` session, checks overlays/labels, MJPEG serving,
green box pixels in the JPEG, stream fps >= 8, stop/release and cleanup.
Evidence (`eval/results/t114_boxes_check.txt`) keeps ids, counts and
timings only — no names and no image copies.

The person at the computer must be visible to the webcam.

Usage (from the repository root, with the project .venv):
    python backend/scripts/t114_boxes_check.py --seconds 30
"""

import argparse
import contextlib
import io
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

import cv2
import numpy as np
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import func, select

from app.core.config import settings
from app.db.session import SessionLocal
from app.main import create_app
from app.models import VideoBox, VideoFrame
from app.services.camera_service import _open_webcam_capture
from app.services.video_service import iter_sample_frames, probe_video

RESULT_FILE = ROOT_DIR / "eval" / "results" / "t114_boxes_check.txt"
VIDEO_FILE = (
    ROOT_DIR / "eval" / "data" / "demo" / "demo_mbappe_6s.webm"
)
SESSION_NAME = "T-114 check"


def _jpeg_bytes(image) -> bytes:
    if isinstance(image, Image.Image):
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=92)
        return buffer.getvalue()
    ok, encoded = cv2.imencode(
        ".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 92]
    )
    if not ok:
        raise RuntimeError("could not encode JPEG")
    return encoded.tobytes()


def find_video_reference(path: Path, engine):
    """Return (PIL image with one face, note) from the clip's frames."""
    if not path.is_file():
        return None, "demo clip missing"
    note = "no face found"
    for sampled in iter_sample_frames(path, settings.video_sample_fps):
        image = Image.fromarray(sampled.image)
        faces = engine.detect_and_embed(image)[: settings.max_faces]
        if len(faces) == 1:
            return image, f"single-face frame at {sampled.time_ms} ms"
        if faces:
            face = max(faces, key=lambda item: item.det_score)
            x, y, width, height = face.bbox
            pad_x = max(2, width // 8)
            pad_y = max(2, height // 8)
            crop = image.crop(
                (
                    max(0, x - pad_x),
                    max(0, y - pad_y),
                    min(image.width, x + width + pad_x),
                    min(image.height, y + height + pad_y),
                )
            )
            crop_faces = engine.detect_and_embed(crop)
            if len(crop_faces) == 1:
                return (
                    crop,
                    f"single-face crop at {sampled.time_ms} ms",
                )
            note = f"multi-face frame at {sampled.time_ms} ms"
    return None, note


def find_webcam_frame(index: int, engine, timeout: float):
    capture = _open_webcam_capture(index)
    if not capture.isOpened():
        return None, "webcam open failed"
    reads = 0
    last_faces = 0
    try:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            ok, frame = capture.read()
            if not ok or frame is None:
                time.sleep(0.05)
                continue
            reads += 1
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            try:
                faces = engine.detect_and_embed(Image.fromarray(rgb))
            except (cv2.error, RuntimeError, ValueError):
                faces = []
            last_faces = len(faces)
            if len(faces) == 1:
                return frame, f"reads={reads} faces=1"
            time.sleep(0.1)
    finally:
        capture.release()
    return None, f"reads={reads} last_faces={last_faces}"


def webcam_can_reopen(index: int, timeout: float = 2.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        capture = _open_webcam_capture(index)
        try:
            if capture.isOpened():
                ok, frame = capture.read()
                if ok and frame is not None:
                    return True
        finally:
            capture.release()
        time.sleep(0.1)
    return False


def wait_for_person(
    client: TestClient, session_id: int, person_id: int, timeout: float
) -> dict | None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        body = client.get(
            f"/api/v1/camera/sessions/{session_id}"
        ).json()
        for row in body["people"]:
            if row.get("person_id") == person_id:
                return row
        time.sleep(0.3)
    return None


def enroll_person(
    client: TestClient,
    state: dict,
    name_suffix: str,
    image_bytes: bytes,
) -> tuple[int | None, str]:
    person = client.post(
        "/api/v1/persons",
        json={
            "name": f"T-114 {name_suffix} {state['suffix']}",
            "category": state["category_key"],
        },
    )
    if person.status_code != 201:
        return None, f"person status={person.status_code}"
    person_id = person.json()["id"]
    state["persons"].append(person_id)
    reference = client.post(
        f"/api/v1/persons/{person_id}/references",
        files=[("files", ("ref.jpg", image_bytes, "image/jpeg"))],
    )
    accepted = (
        reference.status_code == 200
        and len(reference.json().get("accepted", [])) == 1
    )
    return (
        person_id if accepted else None,
        f"person_id={person_id} ref_status={reference.status_code}",
    )


def run_video_checks(
    client: TestClient,
    engine,
    state: dict,
    checks: list[tuple[str, bool, str]],
    stats: dict,
) -> None:
    probe = probe_video(VIDEO_FILE, settings.max_video_seconds)
    reference, note = find_video_reference(VIDEO_FILE, engine)
    checks.append(
        (
            "video reference frame has one face",
            reference is not None,
            f"{note} video={probe.width}x{probe.height}",
        )
    )
    if reference is None:
        return
    person_id, enroll_detail = enroll_person(
        client, state, "video", _jpeg_bytes(reference)
    )
    checks.append(
        (
            "temporary video person enrolled",
            person_id is not None,
            enroll_detail,
        )
    )
    if person_id is None:
        return

    response = client.post(
        "/api/v1/video-analyses",
        files=[
            (
                "video",
                (VIDEO_FILE.name, VIDEO_FILE.read_bytes(), "video/webm"),
            )
        ],
        data={"category": state["category_key"]},
    )
    if response.status_code != 201:
        checks.append(
            (
                "video analysis completed",
                False,
                f"status={response.status_code}",
            )
        )
        return
    body = response.json()
    video_id = body["id"]
    state["video_ids"].append(video_id)
    frames = body["frames"]
    boxes = [box for frame in frames for box in frame["boxes"]]
    matched = [
        box
        for box in boxes
        if box["person_id"] == person_id
        and box["similarity"] is not None
        and box["similarity"] >= body["threshold_used"] - 1e-6
    ]
    width, height = body["width"], body["height"]
    stats["video_id"] = video_id
    stats["video_size"] = f"{width}x{height}"
    stats["video_frames"] = len(frames)
    stats["video_boxes"] = len(boxes)
    stats["video_matched"] = len(matched)
    checks.append(
        (
            "video analysis completed with real engine",
            body["frames_analyzed"] >= 1
            and width == probe.width
            and height == probe.height,
            (
                f"id={video_id} frames_analyzed={body['frames_analyzed']} "
                f"size={width}x{height}"
            ),
        )
    )
    times = [frame["time_ms"] for frame in frames]
    checks.append(
        (
            "one frame row per sampled frame",
            len(frames) == body["frames_analyzed"]
            and times == sorted(times)
            and len(set(times)) == len(times),
            f"frames={len(frames)} times_ok={times == sorted(times)}",
        )
    )
    valid_bounds = bool(boxes) and all(
        box["w"] >= 1
        and box["h"] >= 1
        and box["x"] >= 0
        and box["y"] >= 0
        and box["x"] + box["w"] <= width
        and box["y"] + box["h"] <= height
        for box in boxes
    )
    checks.append(
        (
            "boxes are inside original video pixels",
            valid_bounds,
            f"boxes={len(boxes)} size={width}x{height}",
        )
    )
    checks.append(
        (
            "temporary person matched in video boxes",
            len(matched) >= 1,
            (
                f"matched_boxes={len(matched)} "
                f"max_similarity="
                f"{max((b['similarity'] for b in matched), default=0.0):.4f}"
            ),
        )
    )

    deleted_person = client.delete(f"/api/v1/persons/{person_id}")
    detail = client.get(f"/api/v1/video-analyses/{video_id}").json()
    nulled = all(
        box["person_id"] is None
        for frame in detail["frames"]
        for box in frame["boxes"]
    )
    checks.append(
        (
            "person delete nulls box person ids",
            deleted_person.status_code == 204 and nulled,
            f"delete={deleted_person.status_code} all_null={nulled}",
        )
    )

    video_url = body["video_url"]
    with SessionLocal() as db:
        frame_rows = db.scalars(
            select(VideoFrame).where(
                VideoFrame.video_analysis_id == video_id
            )
        ).all()
        frame_ids = [row.id for row in frame_rows]
        boxes_before = (
            db.scalar(
                select(func.count(VideoBox.id)).where(
                    VideoBox.frame_id.in_(frame_ids)
                )
            )
            or 0
            if frame_ids
            else 0
        )
    deleted_video = client.delete(f"/api/v1/video-analyses/{video_id}")
    with SessionLocal() as db:
        frame_count = (
            db.scalar(
                select(func.count(VideoFrame.id)).where(
                    VideoFrame.video_analysis_id == video_id
                )
            )
            or 0
        )
        box_count = (
            db.scalar(
                select(func.count(VideoBox.id)).where(
                    VideoBox.frame_id.in_(frame_ids)
                )
            )
            or 0
            if frame_ids
            else 0
        )
    checks.append(
        (
            "video delete cascades frames and boxes",
            deleted_video.status_code == 204
            and boxes_before > 0
            and frame_count == 0
            and box_count == 0
            and client.get(video_url).status_code == 404
            and client.get(
                f"/api/v1/video-analyses/{video_id}"
            ).status_code
            == 404,
            (
                f"delete={deleted_video.status_code} "
                f"boxes_before={boxes_before} frames_left={frame_count} "
                f"boxes_left={box_count}"
            ),
        )
    )


def run_webcam_checks(
    client: TestClient,
    engine,
    manager,
    state: dict,
    checks: list[tuple[str, bool, str]],
    stats: dict,
    window: float,
) -> None:
    print(
        "Please face the webcam; waiting for one detected face "
        f"(up to {window:.0f} s) ...",
        flush=True,
    )
    frame, frame_note = find_webcam_frame(
        settings.webcam_index, engine, window
    )
    frame_size = (
        f"{frame.shape[1]}x{frame.shape[0]}" if frame is not None else None
    )
    checks.append(
        (
            "webcam reference frame has one face",
            frame is not None,
            f"size={frame_size} {frame_note}",
        )
    )
    if frame is None:
        return
    person_id, enroll_detail = enroll_person(
        client, state, "cam", _jpeg_bytes(frame)
    )
    checks.append(
        (
            "temporary webcam person enrolled",
            person_id is not None,
            enroll_detail,
        )
    )
    if person_id is None:
        return

    response = client.post(
        "/api/v1/camera/sessions",
        json={
            "name": SESSION_NAME,
            "source": "webcam",
            "category": state["category_key"],
        },
    )
    if response.status_code != 201:
        checks.append(
            (
                "webcam session started",
                False,
                f"status={response.status_code}",
            )
        )
        return
    session_id = response.json()["id"]
    state["session_ids"].append(session_id)
    stats["session_id"] = session_id
    checks.append(
        (
            "webcam session started",
            response.json().get("source") == "webcam",
            (
                f"id={session_id} source={response.json().get('source')} "
                f"connected={response.json().get('connected')}"
            ),
        )
    )

    row = wait_for_person(client, session_id, person_id, max(10.0, window))
    checks.append(
        (
            "temporary webcam person recognized live",
            row is not None,
            (
                f"similarity={row['best_similarity']:.4f}"
                if row
                else "not observed"
            ),
        )
    )

    chunk_ok = False
    with client.stream("GET", "/api/v1/camera/stream") as stream_response:
        if stream_response.status_code == 200:
            chunk = next(stream_response.iter_bytes(), b"")
            chunk_ok = (
                b"--frame" in chunk
                and b"Content-Type: image/jpeg" in chunk
            )
    checks.append(("MJPEG stream serves a frame", chunk_ok, ""))

    stream = manager._stream
    overlays = []
    deadline = time.monotonic() + 5.0
    while time.monotonic() < deadline:
        overlays = list(getattr(stream, "_overlays", []))
        if any(item.known and "%" in item.label for item in overlays):
            break
        time.sleep(0.2)
    known_overlay = next(
        (item for item in overlays if item.known and "%" in item.label),
        None,
    )
    overlay_size = getattr(stream, "_overlay_size", None)
    checks.append(
        (
            "overlay boxes set for the live frame",
            known_overlay is not None and overlay_size is not None,
            (
                f"overlays={len(overlays)} size={overlay_size} "
                f"known_label_has_score={bool(known_overlay)}"
            ),
        )
    )

    green_pixels = 0
    if known_overlay is not None and overlay_size is not None:
        _, jpeg = manager.latest_jpeg()
        if jpeg:
            decoded = cv2.imdecode(
                np.frombuffer(jpeg, dtype=np.uint8), cv2.IMREAD_COLOR
            )
            if decoded is not None:
                scale_x = decoded.shape[1] / overlay_size[0]
                scale_y = decoded.shape[0] / overlay_size[1]
                x1 = max(0, round(known_overlay.x * scale_x))
                y1 = max(0, round(known_overlay.y * scale_y))
                x2 = max(
                    x1 + 1,
                    round((known_overlay.x + known_overlay.w) * scale_x),
                )
                y2 = max(
                    y1 + 1,
                    round((known_overlay.y + known_overlay.h) * scale_y),
                )
                region = decoded[y1:y2, x1:x2].astype(int)
                if region.size:
                    green = (region[:, :, 1] > region[:, :, 2] + 25) & (
                        region[:, :, 1] > region[:, :, 0] + 25
                    )
                    green_pixels = int(green.sum())
    checks.append(
        (
            "JPEG frame contains the drawn green box",
            green_pixels > 0,
            f"green_pixels={green_pixels}",
        )
    )

    start_id = manager.latest_jpeg()[0]
    sample_started = time.monotonic()
    time.sleep(4.0)
    end_id = manager.latest_jpeg()[0]
    elapsed = time.monotonic() - sample_started
    fps = (end_id - start_id) / elapsed if elapsed > 0 else 0.0
    stats["mjpeg_fps"] = fps
    checks.append(
        (
            "MJPEG with overlays keeps at least 8 fps",
            fps >= 8.0,
            f"{fps:.1f} fps over {elapsed:.1f} s",
        )
    )

    stop_started = time.monotonic()
    stopped = client.post(f"/api/v1/camera/sessions/{session_id}/stop")
    stop_seconds = time.monotonic() - stop_started
    reopened = webcam_can_reopen(settings.webcam_index, 2.0)
    checks.append(
        (
            "stop releases webcam within 2 s",
            stopped.status_code == 200
            and stop_seconds <= 2.0
            and reopened,
            (
                f"stop={stop_seconds:.2f}s reopened={reopened} "
                f"status={stopped.status_code}"
            ),
        )
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=30.0)
    args = parser.parse_args()
    window = max(5.0, args.seconds)

    started_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")
    checks: list[tuple[str, bool, str]] = []
    stats: dict = {}
    app = create_app()
    state: dict = {
        "suffix": str(int(time.time())),
        "category_id": None,
        "category_key": None,
        "persons": [],
        "video_ids": [],
        "session_ids": [],
    }

    with TestClient(app) as client:
        engine = app.state.face_engine
        if engine is None:
            checks.append(("face engine ready", False, "model not ready"))
        else:
            category_response = client.post(
                "/api/v1/categories",
                json={"name": f"T-114 temp {state['suffix']}"},
            )
            if category_response.status_code == 201:
                category = category_response.json()
                state["category_id"] = category["id"]
                state["category_key"] = category["key"]
            checks.append(
                (
                    "temporary category created",
                    state["category_key"] is not None,
                    f"status={category_response.status_code}",
                )
            )
            try:
                if state["category_key"] is not None:
                    run_video_checks(
                        client, engine, state, checks, stats
                    )
                    run_webcam_checks(
                        client,
                        engine,
                        app.state.camera,
                        state,
                        checks,
                        stats,
                        window,
                    )
            finally:
                for session_id in state["session_ids"]:
                    with contextlib.suppress(Exception):
                        client.post(
                            f"/api/v1/camera/sessions/{session_id}/stop"
                        )
                    with contextlib.suppress(Exception):
                        client.delete(
                            f"/api/v1/camera/sessions/{session_id}"
                        )
                for video_id in state["video_ids"]:
                    with contextlib.suppress(Exception):
                        client.delete(f"/api/v1/video-analyses/{video_id}")
                for person_id in state["persons"]:
                    with contextlib.suppress(Exception):
                        client.delete(f"/api/v1/persons/{person_id}")
                if state["category_id"] is not None:
                    with contextlib.suppress(Exception):
                        client.delete(
                            f"/api/v1/categories/{state['category_id']}"
                        )
                persons = client.get("/api/v1/persons").json()["items"]
                categories = client.get(
                    "/api/v1/categories"
                ).json()["items"]
                leftover_person = any(
                    row["id"] in state["persons"] for row in persons
                )
                leftover_category = any(
                    row["id"] == state["category_id"]
                    for row in categories
                )
                checks.append(
                    (
                        "temporary data removed",
                        not leftover_person and not leftover_category,
                        (
                            f"person_left={leftover_person} "
                            f"category_left={leftover_category}"
                        ),
                    )
                )

    return finish(started_at, checks, stats)


def finish(
    started_at: str,
    checks: list[tuple[str, bool, str]],
    stats: dict,
) -> int:
    passed = bool(checks) and all(ok for _, ok, _ in checks)
    lines = [
        "T-114 — Bounding boxes in video and live camera",
        f"Run: {started_at}",
        f"Video id: {stats.get('video_id')}",
        f"Video size: {stats.get('video_size')}",
        f"Frame rows: {stats.get('video_frames')}",
        (
            f"Boxes: {stats.get('video_boxes')} "
            f"(matched {stats.get('video_matched')})"
        ),
        f"Session id: {stats.get('session_id')}",
        (
            f"MJPEG fps with overlays: {stats['mjpeg_fps']:.1f}"
            if "mjpeg_fps" in stats
            else "MJPEG fps with overlays: n/a"
        ),
        "",
        "Checks:",
    ]
    for label, ok, detail in checks:
        suffix = f" ({detail})" if detail else ""
        lines.append(f"  {'PASS' if ok else 'FAIL'}  {label}{suffix}")
    lines.append("")
    lines.append(f"RESULT: {'PASS' if passed else 'FAIL'}")
    text = "\n".join(lines) + "\n"
    RESULT_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULT_FILE.write_text(text, encoding="utf-8")
    print(text)
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
