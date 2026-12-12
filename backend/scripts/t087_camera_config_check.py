"""Phase 14 exit: editable camera config (T-087).

Checks the real app/camera configuration path without printing secrets:
public GET has no password, PUT of the saved values works, a session
starts with the saved config, config edits are locked (409) while the
session is active, and they work again after stop. The evidence file is
`eval/results/t087_camera_config_check.txt`.

Usage (from the repository root, with the project .venv):
    python backend/scripts/t087_camera_config_check.py
"""

import sys
from datetime import UTC, datetime
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient

from app.db.session import SessionLocal
from app.main import create_app
from app.services import camera_config_service

RESULT_FILE = ROOT_DIR / "eval" / "results" / "t087_camera_config_check.txt"


def main() -> int:
    started_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")
    with SessionLocal() as db:
        saved = camera_config_service.get_config(db)
    if not saved.ip.strip() or not saved.user.strip():
        lines = [
            "T-087 — Camera config check",
            f"Run: {started_at}",
            "Camera config is not set; save it on the camera page first.",
            "RESULT: FAIL",
        ]
        RESULT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("\n".join(lines))
        return 1

    checks: list[tuple[str, bool, str]] = []
    with TestClient(create_app()) as client:
        public = client.get("/api/v1/camera/config")
        body = public.json()
        checks.append(
            (
                "GET config is public (no password field)",
                public.status_code == 200
                and set(body) == {"ip", "user", "password_set"}
                and "password" not in body,
                "",
            )
        )
        checks.append(
            (
                "password_set is true",
                body.get("password_set") is True,
                "",
            )
        )

        put = client.put(
            "/api/v1/camera/config",
            json={
                "ip": saved.ip,
                "user": saved.user,
                "password": saved.password,
            },
        )
        checks.append(
            (
                "PUT saved config works and stays write-only",
                put.status_code == 200
                and put.json().get("ip") == saved.ip
                and "password" not in put.json(),
                "",
            )
        )

        started = client.post(
            "/api/v1/camera/sessions", json={"name": "T-087 check"}
        )
        checks.append(
            ("session starts with the saved config", started.status_code == 201, "")
        )
        if started.status_code == 201:
            session_id = started.json()["id"]
            conflict = client.put(
                "/api/v1/camera/config",
                json={"ip": saved.ip, "user": saved.user},
            )
            checks.append(
                (
                    "config is locked while a session is active",
                    conflict.status_code == 409
                    and conflict.json()["error"]["code"]
                    == "SESSION_ACTIVE",
                    "",
                )
            )
            stopped = client.post(
                f"/api/v1/camera/sessions/{session_id}/stop"
            )
            checks.append(
                ("session stops", stopped.status_code == 200, "")
            )
            after = client.put(
                "/api/v1/camera/config",
                json={"ip": saved.ip, "user": saved.user},
            )
            checks.append(
                ("config is editable again after stop", after.status_code == 200, "")
            )

    passed = all(ok for _, ok, _ in checks)
    lines = [
        "T-087 — Camera config check",
        f"Run: {started_at}",
        "Camera configured: yes",
        "Password stored: yes (never printed or returned)",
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
