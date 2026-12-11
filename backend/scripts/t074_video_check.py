"""Phase 11 exit: real-model video analysis end-to-end (T-074).

Builds a 9 s slideshow clip from the licensed images in `eval/data`,
enrolls three people through the HTTP API, analyzes the clip with the
real `buffalo_s` model and writes the evidence to
`eval/results/t074_video_check.txt`.

Usage (from the repository root, with the project .venv):
    python backend/scripts/t074_video_check.py
"""

import sys
import tempfile
import time
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

import cv2
import numpy as np
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.db.session import get_db, make_engine
from app.main import create_app

DATA_DIR = ROOT_DIR / "eval" / "data"
RESULT_FILE = ROOT_DIR / "eval" / "results" / "t074_video_check.txt"

CANVAS = (960, 720)
FPS = 10
SEGMENT_SECONDS = 3

# One 3 s segment per test image; identities from eval/ground_truth.json.
SEGMENTS = [
    ("test_obama_dnc.jpg", "Barack Obama"),
    ("test_biden_glasses.jpg", "Joe Biden"),
    ("test_trump.jpg", "__unknown__"),
]

GALLERY = {
    "Barack Obama": [
        "t007_obama_2009.jpg",
        "t007_obama_2012.jpg",
        "ref_obama_3b.jpg",
    ],
    "Joe Biden": [
        "t007_biden_2021.jpg",
        "ref_biden_2013.jpg",
        "ref_biden_3c.jpg",
    ],
    "Angela Merkel": [
        "ref_merkel_2016.jpg",
        "ref_merkel_2019.jpg",
        "ref_merkel_summit.jpg",
    ],
}


def _canvas(path: Path) -> np.ndarray:
    """Fit one image on a dark canvas so every frame has the same size."""
    with Image.open(path) as source:
        image = source.convert("RGB")
        image.thumbnail(CANVAS, Image.Resampling.LANCZOS)
    frame = Image.new("RGB", CANVAS, (32, 32, 32))
    frame.paste(
        image,
        ((CANVAS[0] - image.width) // 2, (CANVAS[1] - image.height) // 2),
    )
    return cv2.cvtColor(np.asarray(frame), cv2.COLOR_RGB2BGR)


def build_clip(tmp_path: Path) -> Path:
    """A slideshow: each image held for `SEGMENT_SECONDS` at `FPS`."""
    path = tmp_path / "t074_clip.mp4"
    writer = cv2.VideoWriter(
        str(path), cv2.VideoWriter_fourcc(*"mp4v"), FPS, CANVAS
    )
    assert writer.isOpened()
    for filename, _ in SEGMENTS:
        frame = _canvas(DATA_DIR / filename)
        for _ in range(SEGMENT_SECONDS * FPS):
            writer.write(frame)
    writer.release()
    return path


def enroll(client: TestClient, name: str, files: list[str]) -> tuple[dict, dict]:
    person = client.post(
        "/api/v1/persons",
        json={"name": name, "category": "other"},
    ).json()
    response = client.post(
        f"/api/v1/persons/{person['id']}/references",
        files=[
            ("files", (filename, (DATA_DIR / filename).read_bytes(), "image/jpeg"))
            for filename in files
        ],
    )
    response.raise_for_status()
    return person, response.json()


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        db_engine = make_engine(tmp_path / "t074.db")
        Base.metadata.create_all(db_engine)
        sessions = sessionmaker(
            bind=db_engine, autoflush=False, expire_on_commit=False
        )
        app = create_app(storage_dir=tmp_path / "storage")

        def override_get_db():
            session = sessions()
            try:
                yield session
            finally:
                session.close()

        app.dependency_overrides[get_db] = override_get_db

        clip = build_clip(tmp_path)
        with TestClient(app) as client:
            health = client.get("/api/v1/health").json()
            enrolled = []
            for name, files in GALLERY.items():
                person, reference = enroll(client, name, files)
                enrolled.append(
                    (person, len(reference["accepted"]), len(reference["rejected"]))
                )

            started = time.perf_counter()
            response = client.post(
                "/api/v1/video-analyses",
                files=[
                    ("video", ("t074_clip.mp4", clip.read_bytes(), "video/mp4"))
                ],
            )
            response.raise_for_status()
            wall_ms = round((time.perf_counter() - started) * 1000)
            video = response.json()
            media_ok = (
                client.get(video["video_url"]).status_code == 200
                and client.get(video["thumb_url"]).status_code == 200
            )
        db_engine.dispose()

        people = {
            row["person"]["name"] if row["person"] else "Unknown": row
            for row in video["people"]
        }
        checks = [
            (
                "Obama recognized in at least 2 sampled frames",
                "Barack Obama" in people
                and people["Barack Obama"]["frames_seen"] >= 2,
            ),
            (
                "Biden recognized (sunglasses segment)",
                "Joe Biden" in people,
            ),
            (
                "Unenrolled faces form the Unknown group",
                "Unknown" in people,
            ),
            (
                "No false match to Merkel",
                "Angela Merkel" not in people,
            ),
            ("NFR-013: analysis within 30 s", wall_ms <= 30_000),
            ("Media URLs load", media_ok),
        ]

        lines = [
            "Phase 11 video end-to-end run with the real model (T-074)",
            (
                f"Date: 2026-12-11; model: {health['model_name']}; "
                f"model_ready={health['model_ready']}"
            ),
            (
                f"Clip: {SEGMENT_SECONDS * len(SEGMENTS)} s, {FPS} fps, "
                f"{CANVAS[0]}x{CANVAS[1]} (slideshow of eval/data images)"
            ),
        ]
        for index, (filename, expected) in enumerate(SEGMENTS):
            start = index * SEGMENT_SECONDS
            end = (index + 1) * SEGMENT_SECONDS
            lines.append(
                f"  {start:>2}.0-{end:>2}.0 s: {filename} [{expected}]"
            )
        lines.append("")
        for person, accepted, rejected in enrolled:
            lines.append(
                f"Enrolled '{person['name']}' (id={person['id']}): "
                f"references accepted={accepted} rejected={rejected}"
            )
        lines += [
            "",
            (
                f"Video analysis id={video['id']} duration_ms="
                f"{video['duration_ms']} sampled_fps={video['sampled_fps']} "
                f"frames={video['frames_analyzed']} "
                f"threshold={video['threshold_used']} "
                f"inference_ms={video['inference_ms']}"
            ),
            (
                f"Wall clock end-to-end: {wall_ms} ms "
                f"({video['inference_ms']} ms inside the engine loop)"
            ),
            "",
            "People detected:",
        ]
        for name, row in sorted(
            people.items(),
            key=lambda item: -item[1]["frames_seen"],
        ):
            score = (
                f"{row['best_similarity']:.4f}"
                if row["best_similarity"] is not None
                else "n/a"
            )
            lines.append(
                f"  {name}: frames={row['frames_seen']}/"
                f"{video['frames_analyzed']} best={score} "
                f"time={row['first_seen_ms'] / 1000:.1f}-"
                f"{row['last_seen_ms'] / 1000:.1f} s"
            )
        lines += ["", "Checks:"]
        for label, passed in checks:
            lines.append(f"  [{'PASS' if passed else 'FAIL'}] {label}")

        RESULT_FILE.parent.mkdir(parents=True, exist_ok=True)
        RESULT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("\n".join(lines))
        print(f"Saved: {RESULT_FILE}")
        if not all(passed for _, passed in checks):
            raise SystemExit(1)


if __name__ == "__main__":
    main()
