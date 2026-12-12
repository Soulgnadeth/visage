"""Phase 17 exit: best face crop per session (T-092).

Starts a real session, waits for a recognized person, checks that exactly
one crop file exists and is served, watches for a better score replacing
the crop, then deletes the test session and confirms the crop files are
gone. Evidence (`eval/results/t092_camera_crop_check.txt`) records ids and
counts only — no names and no image copies.

Usage (from the repository root, with the project .venv):
    python backend/scripts/t092_camera_crop_check.py --seconds 45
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

from app.main import create_app

RESULT_FILE = ROOT_DIR / "eval" / "results" / "t092_camera_crop_check.txt"
SESSION_NAME = "T-092 check"
EXTRA_OBSERVE_SECONDS = 12.0


def session_folder(client: TestClient, session_id: int) -> Path:
    root = client.app.state.storage.root
    return Path(root) / "sessions" / str(session_id)


def crop_files(client: TestClient, session_id: int) -> list[Path]:
    folder = session_folder(client, session_id)
    return sorted(folder.glob("*.jpg")) if folder.exists() else []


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
                "T-092 — Best crop check",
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

        best: dict[int, tuple[float | None, str | None]] = {}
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
        crop_status = None
        crop_type = None
        if first_body is not None:
            for row in first_body["people"]:
                person_id = row["person_id"]
                if person_id is not None:
                    best[person_id] = (
                        row["best_similarity"],
                        row["crop_url"],
                    )
                    if row["crop_url"]:
                        crop_response = client.get(row["crop_url"])
                        crop_status = crop_response.status_code
                        crop_type = crop_response.headers.get(
                            "content-type"
                        )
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
                    old_score, old_url = best[person_id]
                    score = row["best_similarity"]
                    url = row["crop_url"]
                    if (
                        score is not None
                        and old_score is not None
                        and score > old_score + 1e-9
                    ):
                        score_improved = True
                        if url != old_url:
                            crop_changed = True
                    best[person_id] = (score, url)
                time.sleep(0.5)

        files_before = crop_files(client, session_id)
        recognized = len(best)
        crop_urls = [url for _, url in best.values() if url]

        client.post(f"/api/v1/camera/sessions/{session_id}/stop")
        deleted = client.delete(
            f"/api/v1/camera/sessions/{session_id}"
        )
        files_after = crop_files(client, session_id)
        crop_after = (
            client.get(crop_urls[0]).status_code
            if crop_urls
            else None
        )

    checks.extend(
        [
            (
                "session started",
                True,
                "",
            ),
            (
                "person recognized",
                recognized >= 1,
                f"ids={sorted(best)}",
            ),
            (
                "crop URL present",
                bool(crop_urls),
                f"crops={len(crop_urls)}",
            ),
            (
                "crop media is a JPEG",
                crop_status == 200
                and (crop_type or "").startswith("image/jpeg"),
                f"status={crop_status} type={crop_type}",
            ),
            (
                "one crop file per recognized person",
                len(files_before) == recognized and recognized >= 1,
                f"files={len(files_before)} people={recognized}",
            ),
            (
                "improved score replaced the crop",
                (not score_improved) or crop_changed,
                (
                    "score improved"
                    if score_improved
                    else "no higher score observed"
                ),
            ),
            (
                "session delete removes crop rows/files",
                deleted.status_code == 204
                and not files_after
                and (not crop_urls or crop_after == 404),
                (
                    f"delete={deleted.status_code} "
                    f"left={len(files_after)} "
                    f"media_after={crop_after}"
                ),
            ),
        ]
    )

    passed = all(ok for _, ok, _ in checks)
    lines = [
        "T-092 — Best crop check",
        f"Run: {started_at}",
        f"Session id: {session_id}",
        f"Recognition window: {window:.0f} s",
        f"Recognized ids: {sorted(best)}",
        f"Crops found: {len(crop_urls)}",
        f"Crop files before delete: {len(files_before)}",
        f"Score improved during observation: {score_improved}",
        f"Crop replaced on improvement: {crop_changed}",
        "Person-delete keeping the crop is covered by the API tests.",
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
