"""T-062: end-to-end analysis performance on 1/5/20-face images (NFR-001).

Builds 12 MP mosaics (4000x3000) with 1, 5 and 20 faces and times
`POST /api/v1/analyses` through the API with the real `buffalo_s` model
(decode + resize + detection + embedding + matching + files + DB commit +
thumbnail). Median and max of three runs per image. Writes the evidence to
`eval/results/t062_performance.txt`.

Usage (from the repository root, with the project .venv):
    python backend/scripts/t062_performance.py
"""

import io
import math
import statistics
import sys
import tempfile
import time
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.db.session import get_db, make_engine
from app.main import create_app
from app.services.face_engine import InsightFaceEngine

DATA_DIR = ROOT_DIR / "eval" / "data"
RESULT_FILE = ROOT_DIR / "eval" / "results" / "t062_performance.txt"
SOURCE = DATA_DIR / "t007_obama_2012.jpg"
WIDTH, HEIGHT = 4000, 3000  # 12 MP, the NFR-001 upper bound
FACE_COUNTS = (1, 5, 20)
REPEATS = 3
LIMIT_MS = 10_000


def face_patch(engine: InsightFaceEngine) -> Image.Image:
    image = Image.open(SOURCE).convert("RGB")
    faces = engine.detect_and_embed(image)
    face = max(faces, key=lambda item: item.bbox[2] * item.bbox[3])
    x, y, width, height = face.bbox
    margin_x, margin_y = width // 2, height // 2
    return image.crop(
        (
            max(0, x - margin_x),
            max(0, y - margin_y),
            min(image.width, x + width + margin_x),
            min(image.height, y + height + margin_y),
        )
    )


def make_mosaic(patch: Image.Image, count: int) -> Image.Image:
    canvas = Image.new("RGB", (WIDTH, HEIGHT), (235, 235, 235))
    columns = max(1, math.ceil(math.sqrt(count * WIDTH / HEIGHT)))
    rows = max(1, math.ceil(count / columns))
    cell_w, cell_h = WIDTH // columns, HEIGHT // rows
    scale = min(
        cell_w * 0.75 / patch.width,
        cell_h * 0.75 / patch.height,
        500 / max(patch.size),
    )
    tile = patch.resize(
        (max(1, int(patch.width * scale)), max(1, int(patch.height * scale)))
    )
    for index in range(count):
        row, column = divmod(index, columns)
        canvas.paste(
            tile,
            (
                column * cell_w + (cell_w - tile.width) // 2,
                row * cell_h + (cell_h - tile.height) // 2,
            ),
        )
    return canvas


def encode(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=90)
    return buffer.getvalue()


def main() -> None:
    engine = InsightFaceEngine()
    patch = face_patch(engine)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        db_engine = make_engine(tmp_path / "t062.db")
        Base.metadata.create_all(db_engine)
        sessions = sessionmaker(
            bind=db_engine, autoflush=False, expire_on_commit=False
        )
        app = create_app(
            engine_factory=lambda: engine,
            storage_dir=tmp_path / "storage",
        )

        def override_get_db():
            session = sessions()
            try:
                yield session
            finally:
                session.close()

        app.dependency_overrides[get_db] = override_get_db

        lines = [
            "T-062 — end-to-end analysis performance (NFR-001)",
            "Date: 2026-12-10",
            f"Model: {engine.model_name}; {WIDTH}x{HEIGHT} (12 MP) mosaics;",
            f"median/max of {REPEATS} POST /api/v1/analyses requests.",
            "Timed: upload, decode, resize, detection, embedding, matching,",
            "file writes, DB commit and thumbnail. Excludes client-side work.",
            "",
            (
                f"{'faces':>5} {'detected':>8} {'median ms':>9} "
                f"{'max ms':>7} {'server ms':>9} {'<=10 s':>7}"
            ),
        ]

        with TestClient(app, raise_server_exceptions=False) as client:
            all_ok = True
            for count in FACE_COUNTS:
                data = encode(make_mosaic(patch, count))
                durations = []
                detected = 0
                server_ms = 0
                for _ in range(REPEATS):
                    started = time.perf_counter()
                    response = client.post(
                        "/api/v1/analyses",
                        files=[("image", ("mosaic.jpg", data, "image/jpeg"))],
                    )
                    durations.append((time.perf_counter() - started) * 1000)
                    if response.status_code != 201:
                        raise SystemExit(
                            f"POST failed for {count} faces: "
                            f"{response.status_code} {response.text}"
                        )
                    body = response.json()
                    detected = body["face_count"]
                    server_ms = body["inference_ms"]

                median = statistics.median(durations)
                all_ok = all_ok and median <= LIMIT_MS
                line = (
                    f"{count:>5} {detected:>8} {median:>9.0f} "
                    f"{max(durations):>7.0f} {server_ms:>9} "
                    f"{'yes' if median <= LIMIT_MS else 'NO':>7}"
                )
                print(line, flush=True)
                lines.append(line)
                if detected != count:
                    note = f"    note: detected {detected}/{count} faces"
                    print(note, flush=True)
                    lines.append(note)

        db_engine.dispose()

    lines += [
        "",
        "T-008 engine-only comparison (12 MP, detection + embedding only):",
        "  1 face 167 ms; 5 faces 410 ms; 20 faces 1155 ms.",
        "",
        (
            f"All medians are below the {LIMIT_MS / 1000:.0f} s limit."
            if all_ok
            else "At least one median exceeded the limit; see the table."
        ),
    ]
    RESULT_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nSaved: {RESULT_FILE}")


if __name__ == "__main__":
    main()
