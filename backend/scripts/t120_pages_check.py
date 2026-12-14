"""Phase 27 exit: history search API checks (T-120; FR-045, FR-046).

Runs against the real FastAPI app and local DB, creates temporary
analyses/videos/sessions, verifies `query?` search on the three list
endpoints (case, trim, blank, wildcard escaping, 422 length), checks the
browser result written by `frontend/e2e/t120-pages.spec.ts`, and removes
all temporary data. Evidence (`eval/results/t120_pages_check.txt`) keeps
ids and counts only.

Usage (from the repository root, with the project .venv):
    python backend/scripts/t120_pages_check.py
"""

import io
import json
import sys
import tempfile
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

from app.db.session import SessionLocal
from app.main import create_app
from app.models import CameraSession

RESULT_FILE = ROOT_DIR / "eval" / "results" / "t120_pages_check.txt"
BROWSER_FILE = ROOT_DIR / "eval" / "results" / "t120_browser_check.json"


def png(color: str = "red") -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (40, 40), color).save(buffer, format="PNG")
    return buffer.getvalue()


def mp4_seconds(seconds: float = 1.0) -> bytes:
    with tempfile.NamedTemporaryFile(
        suffix=".mp4", delete=False
    ) as handle:
        temp_path = Path(handle.name)
    writer = cv2.VideoWriter(
        str(temp_path), cv2.VideoWriter_fourcc(*"mp4v"), 10, (160, 120)
    )
    if not writer.isOpened():
        temp_path.unlink(missing_ok=True)
        raise RuntimeError("could not open video writer")
    for _ in range(round(seconds * 10)):
        writer.write(np.full((120, 160, 3), 120, np.uint8))
    writer.release()
    data = temp_path.read_bytes()
    temp_path.unlink(missing_ok=True)
    return data


def names(response, key: str = "original_filename") -> list[str]:
    body = response.json()
    return [item[key] for item in body["items"]]


def main() -> int:
    started_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")
    suffix = str(int(time.time()))
    checks: list[tuple[str, bool, str]] = []
    analysis_ids: list[int] = []
    video_ids: list[int] = []
    session_ids: list[int] = []
    app = create_app()

    with TestClient(app) as client:
        engine = app.state.face_engine
        checks.append(("face engine ready", engine is not None, ""))
        try:
            # --- Analyses ---
            analysis_names = [
                f"T120 {suffix} Alpha.png",
                f"T120 {suffix} 100%_.png",
                f"T120 {suffix} Other.png",
            ]
            for name in analysis_names:
                response = client.post(
                    "/api/v1/analyses",
                    files=[("image", (name, png(), "image/png"))],
                )
                assert response.status_code == 201, response.text
                analysis_ids.append(response.json()["id"])
            token = f"T120 {suffix}"
            found = client.get(
                "/api/v1/analyses",
                params={"query": analysis_names[0].upper()},
            )
            checks.append(
                (
                    "analysis search is case-insensitive",
                    names(found) == [analysis_names[0]],
                    f"total={found.json()['total']}",
                )
            )
            trimmed = client.get(
                "/api/v1/analyses", params={"query": f"  {token} Alpha  "}
            )
            checks.append(
                (
                    "analysis search trims whitespace",
                    names(trimmed) == [analysis_names[0]],
                    f"total={trimmed.json()['total']}",
                )
            )
            wildcard = client.get(
                "/api/v1/analyses", params={"query": f"{token} 100%_"}
            )
            checks.append(
                (
                    "analysis search escapes % and _",
                    names(wildcard) == [analysis_names[1]],
                    f"total={wildcard.json()['total']}",
                )
            )
            blank = client.get("/api/v1/analyses", params={"query": "   "})
            all_rows = client.get("/api/v1/analyses", params={"page_size": 100})
            checks.append(
                (
                    "blank analysis query returns all",
                    blank.json()["total"] == all_rows.json()["total"]
                    and len(names(blank)) >= 3,
                    f"total={blank.json()['total']}",
                )
            )
            none = client.get(
                "/api/v1/analyses", params={"query": f"missing-{suffix}"}
            )
            checks.append(
                (
                    "analysis search with no match is empty",
                    none.json()["items"] == [] and none.json()["total"] == 0,
                    f"total={none.json()['total']}",
                )
            )
            too_long = client.get(
                "/api/v1/analyses", params={"query": "x" * 101}
            )
            checks.append(
                (
                    "query longer than 100 is rejected",
                    too_long.status_code == 422
                    and too_long.json()["error"]["code"]
                    == "VALIDATION_ERROR",
                    f"status={too_long.status_code}",
                )
            )

            # --- Videos ---
            video_names = [f"T120 {suffix} Clip.mp4", f"T120 {suffix} 100%_.mp4"]
            clip = mp4_seconds()
            for name in video_names:
                response = client.post(
                    "/api/v1/video-analyses",
                    files=[("video", (name, clip, "video/mp4"))],
                )
                assert response.status_code == 201, response.text
                video_ids.append(response.json()["id"])
            video_found = client.get(
                "/api/v1/video-analyses", params={"query": f"{token} clip"}
            )
            video_wildcard = client.get(
                "/api/v1/video-analyses", params={"query": f"{token} 100%_"}
            )
            checks.append(
                (
                    "video search filters by filename",
                    names(video_found) == [video_names[0]]
                    and names(video_wildcard) == [video_names[1]],
                    (
                        f"clip_total={video_found.json()['total']} "
                        f"wildcard_total={video_wildcard.json()['total']}"
                    ),
                )
            )

            # --- Camera sessions ---
            now = datetime(2026, 12, 14, 10, 0, 0, tzinfo=UTC)
            session_names = [
                f"T120 {suffix} Gate",
                f"T120 {suffix} 100% Door",
                f"T120 {suffix} Yard",
            ]
            with SessionLocal() as db:
                rows = [
                    CameraSession(
                        name=name,
                        status="stopped",
                        started_at=now,
                        ended_at=now,
                    )
                    for name in session_names
                ]
                db.add_all(rows)
                db.commit()
                session_ids = [row.id for row in rows]
            camera_found = client.get(
                "/api/v1/camera/sessions",
                params={"query": f"{token} gate"},
            )
            camera_wildcard = client.get(
                "/api/v1/camera/sessions", params={"query": f"{token} 100%"}
            )
            camera_blank = client.get(
                "/api/v1/camera/sessions", params={"query": f"  {token}  "}
            )
            checks.append(
                (
                    "camera search filters session names",
                    names(camera_found, "name") == [session_names[0]]
                    and names(camera_wildcard, "name") == [session_names[1]]
                    and camera_blank.json()["total"]
                    >= len(session_names),
                    (
                        f"gate={camera_found.json()['total']} "
                        f"wildcard={camera_wildcard.json()['total']} "
                        f"blank={camera_blank.json()['total']}"
                    ),
                )
            )
        finally:
            for session_id in session_ids:
                client.delete(f"/api/v1/camera/sessions/{session_id}")
            for video_id in video_ids:
                client.delete(f"/api/v1/video-analyses/{video_id}")
            for analysis_id in analysis_ids:
                client.delete(f"/api/v1/analyses/{analysis_id}")
            leftover_analyses = any(
                row["id"] in analysis_ids
                for row in client.get(
                    "/api/v1/analyses", params={"page_size": 100}
                ).json()["items"]
            )
            leftover_videos = any(
                row["id"] in video_ids
                for row in client.get(
                    "/api/v1/video-analyses", params={"page_size": 100}
                ).json()["items"]
            )
            leftover_sessions = any(
                row["id"] in session_ids
                for row in client.get(
                    "/api/v1/camera/sessions", params={"page_size": 100}
                ).json()["items"]
            )
            checks.append(
                (
                    "temporary data removed",
                    not leftover_analyses
                    and not leftover_videos
                    and not leftover_sessions,
                    (
                        f"analyses={leftover_analyses} videos={leftover_videos} "
                        f"sessions={leftover_sessions}"
                    ),
                )
            )

    if BROWSER_FILE.is_file():
        browser = json.loads(BROWSER_FILE.read_text(encoding="utf-8"))
        steps = browser.get("steps", {})
        for name, ok in steps.items():
            checks.append((f"browser: {name}", bool(ok), ""))
        checks.append(
            (
                "browser check reported ok",
                bool(browser.get("ok")),
                browser.get("check", ""),
            )
        )
    else:
        checks.append(("browser check result", False, "file missing"))

    passed = bool(checks) and all(ok for _, ok, _ in checks)
    lines = [
        "T-120 — Three-page navigation and history search",
        f"Run: {started_at}",
        (
            f"Temporary analyses: {len(analysis_ids)} "
            f"(ids {analysis_ids})"
        ),
        f"Temporary videos: {len(video_ids)} (ids {video_ids})",
        (
            f"Temporary camera sessions: {len(session_ids)} "
            f"(ids {session_ids})"
        ),
        "",
        "Checks:",
    ]
    for label, ok, detail in checks:
        suffix_text = f" ({detail})" if detail else ""
        lines.append(f"  {'PASS' if ok else 'FAIL'}  {label}{suffix_text}")
    lines.append("")
    lines.append(f"RESULT: {'PASS' if passed else 'FAIL'}")
    text = "\n".join(lines) + "\n"
    RESULT_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULT_FILE.write_text(text, encoding="utf-8")
    print(text)
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
