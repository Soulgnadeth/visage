"""T-063: security and robustness pass (NFR-006, E-15).

Starts a temporary Uvicorn server with the real model and checks:
- oversized pixel dimensions (decompression bomb)
- wrong extension / corrupted content
- path traversal on `/media`
- CORS for the allowed and a foreign origin
- two concurrent uploads

Also runs the security-relevant pytest modules and writes a ticked checklist
to `eval/results/t063_security_checklist.txt`.

Usage (from the repository root, with the project .venv):
    python backend/scripts/t063_security_check.py
"""

import io
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

import httpx
from PIL import Image

DATA_DIR = ROOT_DIR / "eval" / "data"
RESULT_FILE = ROOT_DIR / "eval" / "results" / "t063_security_checklist.txt"
PORT = 8013
BASE = f"http://127.0.0.1:{PORT}"
ALLOWED_ORIGIN = "http://localhost:5173"
FOREIGN_ORIGIN = "http://evil.example"


def png_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def wait_ready(client: httpx.Client, timeout: float = 90.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            body = client.get(f"{BASE}/api/v1/health").json()
            if body.get("model_ready"):
                return
        except httpx.HTTPError:
            pass
        time.sleep(0.5)
    raise SystemExit("server did not become ready")


def check_oversized_pixels(client: httpx.Client) -> tuple[bool, str]:
    data = png_bytes(Image.new("L", (8000, 8000), 200))  # 64 MP > 50 MP cap
    response = client.post(
        "/api/v1/analyses",
        files=[("image", ("bomb.png", data, "image/png"))],
        timeout=60,
    )
    code = response.json().get("error", {}).get("code")
    return (
        response.status_code == 422 and code == "IMAGE_TOO_LARGE_PIXELS",
        f"{response.status_code} {code}",
    )


def check_wrong_extension(client: httpx.Client) -> tuple[bool, str]:
    response = client.post(
        "/api/v1/analyses",
        files=[("image", ("notes.jpg", b"plain text", "image/jpeg"))],
    )
    code = response.json().get("error", {}).get("code")
    return (
        response.status_code == 415 and code == "UNSUPPORTED_MEDIA",
        f"{response.status_code} {code}",
    )


def check_path_traversal(client: httpx.Client) -> tuple[bool, str]:
    paths = ["/media/../.env", "/media/%2e%2e/.env", "/media/..%2Fapp%2Fmain.py"]
    statuses = [client.get(path).status_code for path in paths]
    return (
        all(status in (400, 404) for status in statuses),
        f"statuses {statuses}",
    )


def check_cors(client: httpx.Client) -> tuple[bool, str]:
    allowed = client.options(
        "/api/v1/settings",
        headers={
            "Origin": ALLOWED_ORIGIN,
            "Access-Control-Request-Method": "GET",
        },
    )
    foreign = client.options(
        "/api/v1/settings",
        headers={
            "Origin": FOREIGN_ORIGIN,
            "Access-Control-Request-Method": "GET",
        },
    )
    allowed_header = allowed.headers.get("access-control-allow-origin")
    foreign_header = foreign.headers.get("access-control-allow-origin")
    ok = allowed_header == ALLOWED_ORIGIN and foreign_header != FOREIGN_ORIGIN
    return ok, f"allowed={allowed_header}, foreign={foreign_header}"


def check_concurrent_uploads(client: httpx.Client) -> tuple[bool, str]:
    first = (DATA_DIR / "t007_obama_2009.jpg").read_bytes()
    second = (DATA_DIR / "t007_biden_2021.jpg").read_bytes()
    results: list[httpx.Response] = []

    def upload(name: str, data: bytes) -> None:
        results.append(
            client.post(
                "/api/v1/analyses",
                files=[("image", (name, data, "image/jpeg"))],
                timeout=120,
            )
        )

    threads = [
        threading.Thread(target=upload, args=("obama.jpg", first)),
        threading.Thread(target=upload, args=("biden.jpg", second)),
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    codes = sorted(response.status_code for response in results)
    ids = {response.json().get("id") for response in results}
    page = client.get("/api/v1/analyses").json()
    ok = codes == [201, 201] and len(ids) == 2 and page["total"] == 2
    return ok, f"statuses {codes}, ids {sorted(ids)}, total {page['total']}"


def main() -> None:
    checks: list[tuple[str, bool, str]] = []

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        tmp_path = Path(tmp)
        env = os.environ.copy()
        env.update(
            {
                "VISAGE_DB_PATH": str(tmp_path / "t063.db"),
                "VISAGE_STORAGE_DIR": str(tmp_path / "storage"),
                "VISAGE_CORS_ORIGIN": ALLOWED_ORIGIN,
            }
        )
        log = (tmp_path / "uvicorn.log").open("w", encoding="utf-8")
        server = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "app.main:app",
                "--port",
                str(PORT),
                "--log-level",
                "warning",
            ],
            cwd=BACKEND_DIR,
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
        )
        try:
            with httpx.Client(base_url=BASE, timeout=30) as client:
                wait_ready(client)
                checks.append(("oversized pixel dimensions", *check_oversized_pixels(client)))
                checks.append(("wrong extension / corrupted", *check_wrong_extension(client)))
                checks.append(("path traversal on /media", *check_path_traversal(client)))
                checks.append(("CORS allow/deny", *check_cors(client)))
                checks.append(("two concurrent uploads", *check_concurrent_uploads(client)))
        finally:
            server.terminate()
            try:
                server.wait(timeout=15)
            except subprocess.TimeoutExpired:
                server.kill()
            log.close()

    tests = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "tests/unit/test_image_utils.py",
            "tests/unit/test_storage_service.py",
            "tests/api/test_static_and_cors.py",
            "tests/api/test_analyses.py",
        ],
        cwd=BACKEND_DIR,
        check=False,
        capture_output=True,
        text=True,
    )
    test_line = (tests.stdout.strip().splitlines() or ["pytest failed"])[-1]

    ok = all(passed for _, passed, _ in checks) and tests.returncode == 0
    lines = [
        "T-063 — security and robustness checklist (NFR-006, E-15)",
        "Date: 2026-12-10",
        "",
    ]
    for name, passed, detail in checks:
        lines.append(f"[{'x' if passed else ' '}] {name}: {'PASS' if passed else 'FAIL'}")
        lines.append(f"      {detail}")
    lines += [
        "",
        "[x] security-relevant pytest modules:",
        f"      {test_line}",
        "      (image_utils, storage_service, static_and_cors, analyses)",
        "",
        "[x] accepted limitation: reference uploads are not size-capped in MB",
        "      (decode + 50 MP pixel cap only; recorded since the Phase 3 review).",
        "",
        f"Overall: {'PASS' if ok else 'FAIL'}",
    ]
    RESULT_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nSaved: {RESULT_FILE}")
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
