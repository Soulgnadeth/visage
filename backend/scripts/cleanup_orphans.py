"""Find orphan database rows and files (NFR-010).

Compares the paths stored in `analyses` and `reference_images` with the files
under the storage folder. Reports:
- missing files: a DB row points at a file that does not exist
- orphan files: a file exists that no row references

Usage (from the repository root, with the project .venv):
    python backend/scripts/cleanup_orphans.py [--db PATH] [--storage PATH]
                                             [--delete]

`--delete` removes orphan files only (never DB rows). Exit code 0 = clean,
1 = issues found or remaining, 2 = configuration/database error.
"""

import argparse
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import make_engine
from app.models import (
    Analysis,
    ReferenceImage,
    SessionPerson,
    VideoAnalysis,
    VideoPerson,
)

SKIP_SUFFIXES = (".db", ".db-wal", ".db-shm")
SKIP_NAMES = {".gitkeep"}


def resolve(path: str) -> Path:
    value = Path(path)
    return value if value.is_absolute() else BACKEND_DIR / value


def referenced_paths(session: Session) -> set[str]:
    paths: set[str] = set()
    for analysis in session.scalars(select(Analysis)):
        paths.add(analysis.image_path)
        paths.add(analysis.thumb_path)
    for reference in session.scalars(select(ReferenceImage)):
        paths.add(reference.file_path)
        paths.add(reference.thumb_path)
    for video in session.scalars(select(VideoAnalysis)):
        paths.add(video.video_path)
        paths.add(video.thumb_path)
    for row in session.scalars(select(VideoPerson)):
        paths.add(row.crop_path)
    for row in session.scalars(select(SessionPerson)):
        if row.crop_path:
            paths.add(row.crop_path)
        if row.frame_path:
            paths.add(row.frame_path)
    return {path for path in paths if path}


def disk_paths(root: Path) -> set[str]:
    if not root.exists():
        return set()
    paths = set()
    for path in root.rglob("*"):
        if not path.is_file() or path.name in SKIP_NAMES:
            continue
        if path.suffix in SKIP_SUFFIXES or path.name.endswith(
            (".db-wal", ".db-shm")
        ):
            continue
        paths.add(path.relative_to(root).as_posix())
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=str(settings.db_path))
    parser.add_argument("--storage", default=str(settings.storage_dir))
    parser.add_argument("--delete", action="store_true")
    args = parser.parse_args()

    db_path = resolve(args.db)
    storage_root = resolve(args.storage)
    if not db_path.exists():
        print(f"database not found: {db_path}")
        raise SystemExit(2)

    engine = make_engine(db_path)
    try:
        with Session(engine) as session:
            referenced = referenced_paths(session)
    except Exception as exc:
        print(f"could not read the database: {exc}")
        raise SystemExit(2) from exc
    finally:
        engine.dispose()

    files = disk_paths(storage_root)
    missing = sorted(referenced - files)
    orphans = sorted(files - referenced)

    print(f"storage: {storage_root}")
    print(f"referenced files: {len(referenced)}")
    print(f"files on disk: {len(files)}")
    print(f"missing files: {len(missing)}")
    for path in missing:
        print(f"  missing {path}")
    print(f"orphan files: {len(orphans)}")
    for path in orphans:
        print(f"  orphan {path}")

    if args.delete and orphans:
        for relative in orphans:
            (storage_root / relative).unlink(missing_ok=True)
        print(f"deleted {len(orphans)} orphan file(s)")
        orphans = []

    if missing or orphans:
        raise SystemExit(1)
    print("clean: no orphans")


if __name__ == "__main__":
    main()
