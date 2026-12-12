"""Phase 19 exit: crop + full frame per session (T-096).

Starts a real session, waits for a recognized person, checks that both the
face crop and the full camera frame are served (frame larger than crop),
that a better score replaces both URLs, and that deleting the session
removes both files. Evidence (`eval/results/t096_camera_frame_check.txt`)
keeps ids/counts only — no names or image copies.

Usage (from the repository root, with the project .venv):
    python backend/scripts/t096_camera_frame_check.py --seconds 45
"""

import argparse
import io
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient
from PIL import Image

from app.main import create_app

RESULT_FILE = ROOT_DIR / "eval" / "results" / "t096_camera_frame_check.txt"
SESSION_NAME = "T-096 check"
EXTRA_OBSERVE_SECONDS = 12.0


def session_files(client: TestClient, session_id: int) -> list[Path]:
    root = client.app.state.storage.root
    folder = Path(root) / "sessions" / str(session_id)
    return sorted(folder.glob("*.jpg")) if folder.exists() else []


def image_size(client: TestClient, url: str) -> tuple[int, int]:
    response = client.get(url)
    with Image.open(io.BytesIO(response.content)) as image:
        return image.size


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=45.0)
    args = parser.parse_args()
    window = max(10.0, args.seconds)

    started_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")
    checks: list[tuple[str, bool, str]] = []
    app = create_app()

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/camera/sessions", json={"name": SESSION_NAME}
        )
        if response.status_code != 201:
            lines = [
                "T-096 — Crop + full frame check",
                f"Run: {started_at}",
                f"Session start failed: {response.text}",
                "RESULT: FAIL",
            ]
            RESULT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
            print("\n".join(lines))
            return 1

        session_id = response.json()["id"]
        print(
            f"Session {session_id} started; stand in front of the camera "
            f"for up to {window:.0f} s ..."
        )

        best: dict[int, dict] = {}
        first_body = None
        deadline = time.monotonic() + window
        while time.monotonic() < deadline:
            body = client.get(
                f"/api/v1/camera/sessions/{session_id}"
            ).json()
            if body["people"]:
                first_body = body
                break
            time.sleep(0.5)

        score_improved = False
        crop_changed = False
        frame_changed = False
        media = {}
        sizes = {}
        if first_body is not None:
            for row in first_body["people"]:
                person_id = row["person_id"]
                if person_id is None:
                    continue
                best[person_id] = {
                    "score": row["best_similarity"],
                    "crop": row["crop_url"],
                    "frame": row["frame_url"],
                }
                for kind in ("crop", "frame"):
                    url = row[f"{kind}_url"]
                    if url:
                        media[kind] = client.get(url)
                        sizes[kind] = image_size(client, url)
            observe_deadline = (
                time.monotonic() + EXTRA_OBSERVE_SECONDS
            )
            while time.monotonic() < observe_deadline:
                body = client.get(
                    f"/api/v1/camera/sessions/{session_id}"
                ).json()
                for row in body["people"]:
                    person_id = row["person_id"]
                    if person_id is None or person_id not in best:
                        continue
                    old = best[person_id]
                    score = row["best_similarity"]
                    if (
                        score is not None
                        and old["score"] is not None
                        and score > old["score"] + 1e-9
                    ):
                        score_improved = True
                        if row["crop_url"] != old["crop"]:
                            crop_changed = True
                        if row["frame_url"] != old["frame"]:
                            frame_changed = True
                    best[person_id] = {
                        "score": score,
                        "crop": row["crop_url"],
                        "frame": row["frame_url"],
                    }
                time.sleep(0.5)

        recognized = len(best)
        crop_urls = [
            row["crop"] for row in best.values() if row["crop"]
        ]
        frame_urls = [
            row["frame"] for row in best.values() if row["frame"]
        ]
        files_before = session_files(client, session_id)

        client.post(f"/api/v1/camera/sessions/{session_id}/stop")
        deleted = client.delete(
            f"/api/v1/camera/sessions/{session_id}"
        )
        files_after = session_files(client, session_id)
        crop_after = (
            client.get(crop_urls[0]).status_code if crop_urls else None
        )
        frame_after = (
            client.get(frame_urls[0]).status_code if frame_urls else None
        )

    crop_kind = (media.get("crop").headers.get("content-type", "") if media.get("crop") else "")
    frame_kind = (media.get("frame").headers.get("content-type", "") if media.get("frame") else "")
    crop_size = sizes.get("crop")
    frame_size = sizes.get("frame")

    checks.extend(
        [
            ("session started", True, ""),
            ("person recognized", recognized >= 1, f"ids={sorted(best)}"),
            (
                "crop and frame URLs present",
                bool(crop_urls) and bool(frame_urls),
                f"crop={len(crop_urls)} frame={len(frame_urls)}",
            ),
            (
                "both media are JPEG 200",
                bool(media.get("crop"))
                and bool(media.get("frame"))
                and media["crop"].status_code == 200
                and media["frame"].status_code == 200
                and crop_kind.startswith("image/jpeg")
                and frame_kind.startswith("image/jpeg"),
                f"crop=({crop_kind}) frame=({frame_kind})",
            ),
            (
                "frame is larger than the face crop",
                crop_size is not None
                and frame_size is not None
                and frame_size[0] * frame_size[1]
                > crop_size[0] * crop_size[1],
                f"crop={crop_size} frame={frame_size}",
            ),
            (
                "two files per recognized person",
                len(files_before) == 2 * recognized and recognized >= 1,
                f"files={len(files_before)} people={recognized}",
            ),
            (
                "improved score replaced crop and frame",
                (not score_improved)
                or (crop_changed and frame_changed),
                "score improved" if score_improved else "no higher score",
            ),
            (
                "session delete removes both files",
                deleted.status_code == 204
                and not files_after
                and (not crop_urls or crop_after == 404)
                and (not frame_urls or frame_after == 404),
                (
                    f"delete={deleted.status_code} left={len(files_after)} "
                    f"crop_after={crop_after} frame_after={frame_after}"
                ),
            ),
        ]
    )

    passed = all(ok for _, ok, _ in checks)
    lines = [
        "T-096 — Crop + full frame check",
        f"Run: {started_at}",
        f"Session id: {session_id}",
        f"Recognition window: {window:.0f} s",
        f"Recognized ids: {sorted(best)}",
        f"Files before delete: {len(files_before)}",
        f"Score improved: {score_improved}",
        f"Crop replaced: {crop_changed} | frame replaced: {frame_changed}",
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
