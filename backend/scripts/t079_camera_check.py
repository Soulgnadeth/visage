"""Phase 12 exit: live camera session end-to-end (T-079).

Starts a real session against the Reolink E1 Pro, waits while a person
stays in view, records the recognized person by **id only** (the gallery
holds private individuals, so no names or images are written), checks that
Unknown is not persisted and that no media files are created, tests PTZ
and stop, then writes `eval/results/t079_camera_check.txt`.

Usage (from the repository root, with the project .venv):
    python backend/scripts/t079_camera_check.py --seconds 30

The operator must stand in front of the camera during the run.
"""

import argparse
import sys
import threading
import time
from datetime import UTC, datetime
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.config import settings
from app.db.session import SessionLocal
from app.main import create_app
from app.models import SessionPerson

RESULT_FILE = ROOT_DIR / "eval" / "results" / "t079_camera_check.txt"
MEDIA_DIRS = ("uploads", "videos", "thumbs", "references")
FPS_WINDOW_SECONDS = 5.0


def media_files() -> set[Path]:
    root = Path(settings.storage_dir)
    if not root.is_absolute():
        root = BACKEND_DIR / root
    files: set[Path] = set()
    for name in MEDIA_DIRS:
        folder = root / name
        if folder.exists():
            files |= {path for path in folder.rglob("*") if path.is_file()}
    return files


def measure_fps(client: TestClient, seconds: float) -> float:
    counts: list[int] = []
    errors: list[str] = []
    stop = threading.Event()

    def reader() -> None:
        try:
            with client.stream("GET", "/api/v1/camera/stream") as response:
                for chunk in response.iter_bytes():
                    counts.append(chunk.count(b"--frame"))
                    if stop.is_set():
                        break
        except Exception as exc:  # noqa: BLE001 - report any stream failure
            errors.append(str(exc))

    started = time.monotonic()
    thread = threading.Thread(target=reader, daemon=True)
    thread.start()
    stop.wait(seconds)
    elapsed = time.monotonic() - started
    stop.set()
    thread.join(timeout=3.0)
    if errors:
        raise RuntimeError(errors[0])
    return sum(counts) / elapsed


def poll_session(
    client: TestClient, session_id: int, seconds: float
) -> tuple[dict[int, dict], int]:
    recognized: dict[int, dict] = {}
    unknown_sightings = 0
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        body = client.get(
            f"/api/v1/camera/sessions/{session_id}"
        ).json()
        unknown_sightings = max(
            unknown_sightings, body["unknown_sightings"]
        )
        for row in body["people"]:
            person_id = row["person_id"]
            if person_id is not None:
                recognized[person_id] = row
        time.sleep(0.5)
    return recognized, unknown_sightings


def span_seconds(row: dict) -> float:
    def parse(value: str) -> datetime:
        parsed = datetime.fromisoformat(value)
        return (
            parsed.replace(tzinfo=UTC)
            if parsed.tzinfo is None
            else parsed
        )

    return (parse(row["last_seen"]) - parse(row["first_seen"])).total_seconds()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=30.0)
    args = parser.parse_args()
    window = max(5.0, args.seconds)

    before_files = media_files()
    app = create_app()
    lines: list[str] = []
    checks: list[tuple[str, bool, str]] = []
    started_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")

    with TestClient(app) as client:
        health = client.get("/api/v1/health").json()
        checks.append(
            ("face model ready", bool(health.get("model_ready")), "")
        )
        start_clock = time.perf_counter()
        response = client.post("/api/v1/camera/sessions")
        start_ms = (time.perf_counter() - start_clock) * 1000
        if response.status_code != 201:
            lines.append(f"Camera session failed: {response.text}")
            RESULT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
            print("\n".join(lines))
            return 1

        session = response.json()
        session_id = session["id"]
        print(
            f"Session {session_id} started; stand in front of the camera "
            f"for {window:.0f} s ..."
        )
        fps = measure_fps(client, FPS_WINDOW_SECONDS)
        recognized, unknown_sightings = poll_session(
            client, session_id, window
        )

        ptz_clock = time.perf_counter()
        move = client.post(
            "/api/v1/camera/ptz",
            json={"direction": "up", "action": "start", "speed": 0.2},
        )
        time.sleep(0.2)
        move_stop = client.post(
            "/api/v1/camera/ptz",
            json={"direction": "up", "action": "stop", "speed": 0.2},
        )
        time.sleep(0.2)
        client.post(
            "/api/v1/camera/ptz",
            json={"direction": "down", "action": "start", "speed": 0.2},
        )
        time.sleep(0.2)
        client.post(
            "/api/v1/camera/ptz",
            json={"direction": "down", "action": "stop", "speed": 0.2},
        )
        ptz_ms = (time.perf_counter() - ptz_clock) * 1000

        stop_clock = time.perf_counter()
        stopped = client.post(
            f"/api/v1/camera/sessions/{session_id}/stop"
        )
        stop_ms = (time.perf_counter() - stop_clock) * 1000
        stopped_body = stopped.json()
        detail = client.get(
            f"/api/v1/camera/sessions/{session_id}"
        ).json()

    with SessionLocal() as db:
        rows = db.scalars(
            select(SessionPerson).where(
                SessionPerson.session_id == session_id
            )
        ).all()
        db_rows = len(rows)
        null_rows = sum(1 for row in rows if row.person_id is None)

    new_files = media_files() - before_files
    recognized_present = len(recognized) >= 1
    cadence_ok = recognized_present and all(
        row["sightings"] >= max(2.0, span_seconds(row) / 2.0)
        for row in recognized.values()
    )
    ptz_ok = (
        move.status_code == 204
        and move_stop.status_code == 204
        and ptz_ms < 5000
    )
    stop_ok = (
        stopped.status_code == 200
        and stopped_body.get("status") == "stopped"
        and stopped_body.get("ended_at") is not None
        and stop_ms <= 2000
    )
    checks.extend(
        [
            (
                "at least one enrolled person recognized",
                recognized_present,
                f"ids={sorted(recognized)}",
            ),
            (
                "one row per person (no per-frame rows)",
                db_rows == len(recognized) and recognized_present,
                f"rows={db_rows} people={len(recognized)}",
            ),
            (
                "unknown faces not persisted",
                null_rows == 0,
                f"unknown_sightings={unknown_sightings} null_rows={null_rows}",
            ),
            (
                "no images or media files saved",
                len(new_files) == 0,
                f"new_files={len(new_files)}",
            ),
            (
                "MJPEG >= 8 fps",
                fps >= 8.0,
                f"fps={fps:.1f}",
            ),
            (
                "recognition at least every 2 s",
                cadence_ok,
                ", ".join(
                    f"id={pid} sightings={row['sightings']}"
                    for pid, row in sorted(recognized.items())
                )
                or "no person",
            ),
            ("PTZ responds", ptz_ok, f"elapsed_ms={ptz_ms:.0f}"),
            (
                "stop releases the camera within 2 s",
                stop_ok,
                f"elapsed_ms={stop_ms:.0f}",
            ),
        ]
    )
    checks.append(
        (
            "session ended with ended_at",
            detail.get("status") == "stopped"
            and detail.get("ended_at") is not None,
            "",
        )
    )

    passed = all(ok for _, ok, _ in checks)
    lines = [
        "T-079 — Live camera session check",
        f"Run: {started_at}",
        f"Session id: {session_id}",
        f"Session start: {start_ms:.0f} ms",
        f"Enrolled gallery people: {len(recognized)} recognized in this run",
        f"Recognition window: {window:.0f} s",
        f"MJPEG frame rate: {fps:.1f} fps ({FPS_WINDOW_SECONDS:.0f} s)",
        f"Unknown sightings (in memory only): {unknown_sightings}",
        f"Session stop: {stop_ms:.0f} ms",
        f"New media files: {len(new_files)}",
        "",
        "Recognized people (ids only; names intentionally omitted):",
    ]
    if not recognized:
        lines.append("  none")
    for person_id, row in sorted(recognized.items()):
        lines.append(
            f"  id={person_id} sightings={row['sightings']} "
            f"first={row['first_seen']} last={row['last_seen']} "
            f"best={row['best_similarity']}"
        )
    lines.append("")
    lines.append("Checks:")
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
