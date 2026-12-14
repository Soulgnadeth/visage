"""Phase 23 exit: computer webcam sessions (T-109; FR-039, FR-040).

Captures a webcam frame with one face, enrolls a temporary person from
it, runs a real `webcam` session with the real face engine, checks the
source, MJPEG relay, live recognition, crop/frame files, PTZ rejection,
stop/release, continue and cleanup. Evidence
(`eval/results/t109_webcam_check.txt`) keeps ids, counts and timings
only — no names and no image copies.

The person at the computer must be visible to the webcam.

Usage (from the repository root, with the project .venv):
    python backend/scripts/t109_webcam_check.py --seconds 30
"""

import argparse
import contextlib
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

import cv2
from fastapi.testclient import TestClient
from PIL import Image

from app.core.config import settings
from app.main import create_app
from app.services.camera_service import _open_webcam_capture

RESULT_FILE = ROOT_DIR / "eval" / "results" / "t109_webcam_check.txt"
SESSION_NAME = "T-109 webcam check"


def session_folder(client: TestClient, session_id: int) -> Path:
    root = client.app.state.storage.root
    return Path(root) / "sessions" / str(session_id)


def session_files(client: TestClient, session_id: int) -> list[Path]:
    folder = session_folder(client, session_id)
    return sorted(folder.glob("*.jpg")) if folder.exists() else []


def find_face_frame(
    index: int, engine, timeout: float
) -> tuple[object | None, str]:
    """Read webcam frames until exactly one face is detected."""
    capture = _open_webcam_capture(index)
    if not capture.isOpened():
        return None, "webcam open failed"
    last_faces = 0
    reads = 0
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


def download_capture(index: int, timeout: float = 2.0) -> bool:
    """Check the webcam can be opened again (device released)."""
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


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=30.0)
    args = parser.parse_args()
    window = max(5.0, args.seconds)

    started_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")
    checks: list[tuple[str, bool, str]] = []
    app = create_app()
    suffix = str(int(time.time()))
    category_key: str | None = None
    category_id: int | None = None
    person_id: int | None = None
    session_id: int | None = None
    cleanup_ok = False

    with TestClient(app) as client:
        engine = app.state.face_engine
        if engine is None:
            lines = [
                "T-109 — Computer webcam check",
                f"Run: {started_at}",
                "Face engine is not ready.",
                "RESULT: FAIL",
            ]
            RESULT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
            print("\n".join(lines))
            return 1

        print(
            "Please face the webcam; waiting for one detected face "
            f"(up to {window:.0f} s) ..."
        )
        frame, frame_note = find_face_frame(
            settings.webcam_index, engine, window
        )
        frame_size = (
            (frame.shape[1], frame.shape[0]) if frame is not None else None
        )

        try:
            if frame is None:
                checks.append(
                    ("webcam frame with one face", False, frame_note)
                )
                return finish(
                    started_at, checks, None, None, None, False
                )
            checks.append(
                (
                    "webcam frame with one face",
                    True,
                    f"size={frame_size[0]}x{frame_size[1]} {frame_note}",
                )
            )

            category_response = client.post(
                "/api/v1/categories",
                json={"name": f"T-109 temp {suffix}"},
            )
            if category_response.status_code == 201:
                category_key = category_response.json()["key"]
                category_id = category_response.json()["id"]
            person_response = client.post(
                "/api/v1/persons",
                json={
                    "name": f"T-109 temp {suffix}",
                    "category": category_key or "other",
                },
            )
            if person_response.status_code == 201:
                person_id = person_response.json()["id"]
            ok, encoded = cv2.imencode(".jpg", frame)
            reference = client.post(
                f"/api/v1/persons/{person_id}/references",
                files=[
                    (
                        "files",
                        ("t109_ref.jpg", encoded.tobytes(), "image/jpeg"),
                    )
                ]
                if ok
                else [],
            )
            accepted = (
                reference.status_code == 200
                and len(reference.json().get("accepted", [])) == 1
            )
            checks.append(
                (
                    "temporary person enrolled",
                    person_id is not None and accepted,
                    f"person_id={person_id} status={reference.status_code}",
                )
            )

            response = client.post(
                "/api/v1/camera/sessions",
                json={
                    "name": SESSION_NAME,
                    "source": "webcam",
                    "category": category_key,
                },
            )
            started = response.status_code == 201
            if started:
                created = response.json()
                session_id = created["id"]
            source_ok = started and created.get("source") == "webcam"
            checks.append(
                (
                    "webcam session started with source",
                    started and source_ok,
                    (
                        f"id={session_id} status={response.status_code} "
                        f"source={created.get('source') if started else None} "
                        f"connected={created.get('connected') if started else None}"
                    ),
                )
            )
            if not started:
                return finish(
                    started_at, checks, session_id, person_id,
                    category_key, False,
                )

            recognized_row: dict | None = None
            last_body = {"unknown_sightings": 0, "people": []}
            deadline = time.monotonic() + max(10.0, window)
            while time.monotonic() < deadline:
                last_body = client.get(
                    f"/api/v1/camera/sessions/{session_id}"
                ).json()
                for row in last_body["people"]:
                    if row.get("person_id") == person_id:
                        recognized_row = row
                        break
                if recognized_row is not None:
                    break
                time.sleep(0.3)
            checks.append(
                (
                    "temporary person recognized live",
                    recognized_row is not None,
                    (
                        f"similarity={recognized_row['best_similarity']:.4f} "
                        f"sightings={recognized_row['sightings']}"
                        if recognized_row
                        else (
                            "not observed "
                            f"unknown_sightings="
                            f"{last_body['unknown_sightings']} "
                            f"people={len(last_body['people'])}"
                        )
                    ),
                )
            )

            chunk_ok = False
            with client.stream("GET", "/api/v1/camera/stream") as stream:
                if stream.status_code == 200:
                    chunk = next(stream.iter_bytes(), b"")
                    chunk_ok = (
                        b"--frame" in chunk
                        and b"Content-Type: image/jpeg" in chunk
                    )
            checks.append(("MJPEG stream serves a frame", chunk_ok, ""))

            image_ok = False
            image_detail = "no crop/frame"
            if recognized_row:
                crop_url = recognized_row.get("crop_url")
                frame_url = recognized_row.get("frame_url")
                crop = client.get(crop_url) if crop_url else None
                full = client.get(frame_url) if frame_url else None
                image_ok = (
                    crop is not None
                    and full is not None
                    and crop.status_code == 200
                    and full.status_code == 200
                    and crop.headers.get("content-type", "").startswith(
                        "image/jpeg"
                    )
                    and full.headers.get("content-type", "").startswith(
                        "image/jpeg"
                    )
                )
                image_detail = (
                    f"crop={crop.status_code if crop else None} "
                    f"frame={full.status_code if full else None}"
                )
            checks.append(
                ("crop and full frame served", image_ok, image_detail)
            )

            ptz = client.post(
                "/api/v1/camera/ptz",
                json={"direction": "left", "action": "start"},
            )
            checks.append(
                (
                    "PTZ rejected for webcam",
                    ptz.status_code == 400
                    and ptz.json()["error"]["code"] == "BAD_REQUEST",
                    f"status={ptz.status_code}",
                )
            )

            history = client.get("/api/v1/camera/sessions").json()
            item = next(
                (
                    row
                    for row in history["items"]
                    if row["id"] == session_id
                ),
                None,
            )
            checks.append(
                (
                    "history records source webcam",
                    item is not None and item.get("source") == "webcam",
                    f"source={item.get('source') if item else None}",
                )
            )

            crop_url = recognized_row.get("crop_url") if recognized_row else None
            frame_url = (
                recognized_row.get("frame_url") if recognized_row else None
            )
            files_before = session_files(client, session_id)

            stop_started = time.monotonic()
            stopped = client.post(
                f"/api/v1/camera/sessions/{session_id}/stop"
            )
            stop_seconds = time.monotonic() - stop_started
            released = download_capture(settings.webcam_index, 2.0)
            stop_body = stopped.json() if stopped.status_code == 200 else {}
            checks.append(
                (
                    "stop releases webcam within 2 s",
                    stopped.status_code == 200
                    and stop_body.get("status") == "stopped"
                    and stop_body.get("source") == "webcam"
                    and stop_seconds <= 2.0
                    and released,
                    (
                        f"stop={stop_seconds:.2f}s reopened={released} "
                        f"files_before={len(files_before)}"
                    ),
                )
            )

            continued = client.post(
                f"/api/v1/camera/sessions/{session_id}/continue"
            )
            continued_body = (
                continued.json() if continued.status_code == 200 else {}
            )
            connected = False
            if continued.status_code == 200:
                deadline = time.monotonic() + 5.0
                while time.monotonic() < deadline:
                    detail = client.get(
                        f"/api/v1/camera/sessions/{session_id}"
                    ).json()
                    if detail.get("connected"):
                        connected = True
                        break
                    time.sleep(0.2)
            checks.append(
                (
                    "continue reuses webcam source",
                    continued.status_code == 200
                    and continued_body.get("id") == session_id
                    and continued_body.get("source") == "webcam"
                    and connected,
                    (
                        f"status={continued.status_code} "
                        f"source={continued_body.get('source')} "
                        f"connected={connected}"
                    ),
                )
            )
            client.post(f"/api/v1/camera/sessions/{session_id}/stop")

            deleted = client.delete(
                f"/api/v1/camera/sessions/{session_id}"
            )
            files_after = session_files(client, session_id)
            crop_after = (
                client.get(crop_url).status_code if crop_url else None
            )
            frame_after = (
                client.get(frame_url).status_code if frame_url else None
            )
            checks.append(
                (
                    "session delete removes session files",
                    deleted.status_code == 204
                    and not files_after
                    and (crop_url is None or crop_after == 404)
                    and (frame_url is None or frame_after == 404),
                    (
                        f"delete={deleted.status_code} "
                        f"left={len(files_after)} "
                        f"crop_after={crop_after} frame_after={frame_after}"
                    ),
                )
            )
        finally:
            if session_id is not None:
                with contextlib.suppress(Exception):
                    client.post(
                        f"/api/v1/camera/sessions/{session_id}/stop"
                    )
                with contextlib.suppress(Exception):
                    client.delete(f"/api/v1/camera/sessions/{session_id}")
            if person_id is not None:
                with contextlib.suppress(Exception):
                    client.delete(f"/api/v1/persons/{person_id}")
            if category_id is not None:
                with contextlib.suppress(Exception):
                    client.delete(f"/api/v1/categories/{category_id}")
            persons = client.get("/api/v1/persons").json()
            categories = client.get("/api/v1/categories").json()
            leftover_person = any(
                row["id"] == person_id for row in persons["items"]
            )
            leftover_category = any(
                row["key"] == category_key for row in categories["items"]
            )
            cleanup_ok = not leftover_person and not leftover_category
            checks.append(
                (
                    "temporary person and category removed",
                    cleanup_ok,
                    (
                        f"person_left={leftover_person} "
                        f"category_left={leftover_category}"
                    ),
                )
            )

    return finish(started_at, checks, session_id, person_id, category_key, cleanup_ok)


def finish(
    started_at: str,
    checks: list[tuple[str, bool, str]],
    session_id: int | None,
    person_id: int | None,
    category_key: str | None,
    cleanup_ok: bool,
) -> int:
    passed = bool(checks) and all(ok for _, ok, _ in checks)
    lines = [
        "T-109 — Computer webcam check",
        f"Run: {started_at}",
        f"Session id: {session_id}",
        f"Temporary person id: {person_id}",
        f"Temporary category used: {bool(category_key)}",
        f"Cleanup ok: {cleanup_ok}",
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
