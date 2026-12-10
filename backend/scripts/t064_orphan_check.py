"""T-064: run cleanup_orphans after the failure tests (NFR-010).

Runs `tests/api/test_analysis_failures.py` with a persistent pytest basetemp,
then runs `cleanup_orphans.py` against every temporary database/storage pair
the tests produced. Also plants an orphan file in a scratch pair to prove the
checker detects one. Writes the evidence to
`eval/results/t064_orphan_check.txt`.

Usage (from the repository root, with the project .venv):
    python backend/scripts/t064_orphan_check.py
"""

import subprocess
import sys
import tempfile
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.db.init_db import init_db
from app.db.session import make_engine

CLEANUP = BACKEND_DIR / "scripts" / "cleanup_orphans.py"
RESULT_FILE = ROOT_DIR / "eval" / "results" / "t064_orphan_check.txt"


def run_cleanup(db: Path, storage: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            sys.executable,
            str(CLEANUP),
            "--db",
            str(db),
            "--storage",
            str(storage),
        ],
        cwd=BACKEND_DIR,
        check=False,
        capture_output=True,
        text=True,
    )


def counts(output: str) -> str:
    parts = []
    for line in output.splitlines():
        if line.startswith(("missing files:", "orphan files:")):
            parts.append(line.strip())
    return "; ".join(parts) or "no counts"


def main() -> None:
    base = Path(tempfile.mkdtemp(prefix="visage_t064_"))
    basetemp = base / "pytest"
    pytest = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "tests/api/test_analysis_failures.py",
            f"--basetemp={basetemp}",
        ],
        cwd=BACKEND_DIR,
        check=False,
        capture_output=True,
        text=True,
    )
    pytest_line = (pytest.stdout.strip().splitlines() or ["pytest failed"])[-1]
    ok = pytest.returncode == 0

    lines = [
        "T-064 — orphan check after the failure tests (NFR-010)",
        "Date: 2026-12-10",
        "",
        "[x] failure tests:", f"      {pytest_line}",
        "",
        "cleanup_orphans.py on each failure-test database:",
    ]

    directories = sorted(
        path for path in basetemp.glob("test_*") if path.is_dir()
    )
    if not directories:
        ok = False
        lines.append("  no test directories found")

    for directory in directories:
        databases = sorted(directory.glob("*.db"))
        if not databases:
            ok = False
            lines.append(f"  {directory.name}: no database found")
            continue
        storage = directory / "storage"
        for database in databases:
            result = run_cleanup(database, storage)
            clean = result.returncode == 0
            ok = ok and clean
            lines.append(
                f"  [{'x' if clean else ' '}] {directory.name}: "
                f"exit {result.returncode} ({counts(result.stdout)})"
            )

    scratch = base / "scratch"
    scratch_db = scratch / "scratch.db"
    scratch_storage = scratch / "storage"
    scratch_storage.mkdir(parents=True)
    (scratch_storage / "stray.jpg").write_bytes(b"orphan")
    engine = make_engine(scratch_db)
    init_db(bind=engine)
    engine.dispose()
    sanity = run_cleanup(scratch_db, scratch_storage)
    detected = sanity.returncode == 1 and "orphan files: 1" in sanity.stdout
    ok = ok and detected
    lines += [
        "",
        "[x] checker sanity (planted orphan):",
        (
            f"  [{'x' if detected else ' '}] exit {sanity.returncode} "
            f"({counts(sanity.stdout)})"
        ),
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
