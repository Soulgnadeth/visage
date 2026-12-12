"""Phase 13 exit: named session, continue and CSV (T-083).

Starts a named session on the real camera, waits for a recognized person,
stops it, validates the CSV export in memory, continues the same session
and checks that sightings grow while `first_seen` is kept. Evidence is
written to `eval/results/t083_camera_named_check.txt` with **ids only** —
the CSV itself (which contains private names) is never written to disk.

Usage (from the repository root, with the project .venv):
    python backend/scripts/t083_camera_named_check.py --seconds 45
"""

import argparse
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import create_app

RESULT_FILE = ROOT_DIR / "eval" / "results" / "t083_camera_named_check.txt"
MEDIA_DIRS = ("uploads", "videos", "thumbs", "references")
SESSION_NAME = "T-083 check"
CSV_HEADER = (
    "session_name,started_at,ended_at,person,first_seen,"
    "last_seen,sightings,best_similarity"
)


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


def wait_for_person(
    client: TestClient, session_id: int, seconds: float
) -> dict:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        body = client.get(
            f"/api/v1/camera/sessions/{session_id}"
        ).json()
        if body["people"]:
            return body
        time.sleep(0.5)
    return client.get(
        f"/api/v1/camera/sessions/{session_id}"
    ).json()


def wait_for_growth(
    client: TestClient, session_id: int, person_id: int, baseline: int
):
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        detail = client.get(
            f"/api/v1/camera/sessions/{session_id}"
        ).json()
        row = next(
            (
                person
                for person in detail["people"]
                if person["person_id"] == person_id
            ),
            None,
        )
        if row is not None and row["sightings"] > baseline:
            return row
        time.sleep(0.5)
    return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=45.0)
    args = parser.parse_args()
    window = max(10.0, args.seconds)

    before_files = media_files()
    lines: list[str] = []
    checks: list[tuple[str, bool, str]] = []
    started_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")
    app = create_app()

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/camera/sessions", json={"name": SESSION_NAME}
        )
        if response.status_code != 201:
            lines = [
                "T-083 — Named session, continue and CSV check",
                f"Run: {started_at}",
                f"Session start failed: {response.text}",
                "RESULT: FAIL",
            ]
            RESULT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
            print("\n".join(lines))
            return 1

        session = response.json()
        session_id = session["id"]
        print(
            f"Session {session_id} started; stand in front of the camera "
            f"for {window:.0f} s ..."
        )

        body = wait_for_person(client, session_id, window)
        people = body["people"]
        first = people[0] if people else None

        clock = time.perf_counter()
        client.post(f"/api/v1/camera/sessions/{session_id}/stop")
        stop_ms = (time.perf_counter() - clock) * 1000

        csv_response = client.get(
            f"/api/v1/camera/sessions/{session_id}/export.csv"
        )
        csv_text = (
            csv_response.content.decode("utf-8-sig")
            if csv_response.status_code == 200
            else ""
        )
        csv_lines = csv_text.splitlines()
        csv_bom = csv_response.content.startswith(b"\xef\xbb\xbf")

        continued = client.post(
            f"/api/v1/camera/sessions/{session_id}/continue"
        )
        continued_body = continued.json()
        grown = None
        if continued.status_code == 200 and first is not None:
            grown = wait_for_growth(
                client,
                session_id,
                first["person_id"],
                first["sightings"],
            )

        clock = time.perf_counter()
        stopped_again = client.post(
            f"/api/v1/camera/sessions/{session_id}/stop"
        )
        stop2_ms = (time.perf_counter() - clock) * 1000

        history = client.get("/api/v1/camera/sessions").json()
        history_item = next(
            (
                item
                for item in history["items"]
                if item["id"] == session_id
            ),
            None,
        )

    new_files = media_files() - before_files
    recognized = first is not None
    csv_ok = (
        csv_response.status_code == 200
        and csv_bom
        and bool(csv_lines)
        and csv_lines[0] == CSV_HEADER
        and SESSION_NAME in csv_text
        and len(csv_lines) - 1 == len(people)
        and "Unknown" not in csv_text
    )
    continue_ok = (
        continued.status_code == 200
        and continued_body.get("id") == session_id
        and continued_body.get("name") == SESSION_NAME
        and continued_body.get("status") == "active"
        and continued_body.get("ended_at") is None
    )
    growth_ok = (
        grown is not None
        and recognized
        and grown["first_seen"] == first["first_seen"]
    )
    history_ok = (
        history_item is not None
        and history_item["name"] == SESSION_NAME
        and history_item["status"] == "stopped"
        and history_item["people_count"] == len(people)
    )
    checks.extend(
        [
            (
                "named session created",
                session["name"] == SESSION_NAME,
                SESSION_NAME,
            ),
            (
                "enrolled person recognized",
                recognized,
                f"ids={sorted(p['person_id'] for p in people)}",
            ),
            (
                "CSV export valid (BOM, header, rows, no Unknown)",
                csv_ok,
                f"rows={max(0, len(csv_lines) - 1)}",
            ),
            (
                "stop within 2 s",
                stop_ms <= 2000,
                f"elapsed_ms={stop_ms:.0f}",
            ),
            (
                "continue reopens same session",
                continue_ok,
                f"status={continued_body.get('status')}",
            ),
            (
                "sightings grow and first_seen is kept",
                growth_ok,
                (
                    f"sightings {first['sightings']} -> "
                    f"{grown['sightings']}"
                    if grown is not None and first is not None
                    else "no growth"
                ),
            ),
            (
                "second stop within 2 s",
                stopped_again.status_code == 200 and stop2_ms <= 2000,
                f"elapsed_ms={stop2_ms:.0f}",
            ),
            (
                "history lists the named session",
                history_ok,
                f"items={history['total']}",
            ),
            (
                "no images or media files saved",
                len(new_files) == 0,
                f"new_files={len(new_files)}",
            ),
        ]
    )

    passed = all(ok for _, ok, _ in checks)
    lines = [
        "T-083 — Named session, continue and CSV check",
        f"Run: {started_at}",
        f"Session id: {session_id}",
        f"Session name: {SESSION_NAME}",
        f"Recognition window: {window:.0f} s",
        (
            "Recognized people (ids only; names omitted): "
            f"{sorted(p['person_id'] for p in people)}"
        ),
        f"CSV rows: {max(0, len(csv_lines) - 1)} (not written to disk)",
        f"First stop: {stop_ms:.0f} ms",
        f"Continue status: {continued_body.get('status')}",
        f"Second stop: {stop2_ms:.0f} ms",
        f"New media files: {len(new_files)}",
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
