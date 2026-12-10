"""T-008 spike: inference timing (NFR-001, AD-07).

Builds synthetic mosaics with 1, 5 and 20 faces at ~1, 4, 8 and 12 MP and
times detection + embedding twice: on the full-resolution image and on the
copy resized to a 1600 px long side (the AD-07 approach).

Usage (from the repository root, with the project .venv):
    python backend/scripts/spike_t008.py [MODEL_NAME]   # default: buffalo_s
"""

import math
import statistics
import sys
import time
from pathlib import Path

import cv2
import numpy as np
from insightface.app import FaceAnalysis

MODEL_NAME = sys.argv[1] if len(sys.argv) > 1 else "buffalo_s"
MAX_SIDE = 1600
RESOLUTIONS_MP = (1, 4, 8, 12)
FACE_COUNTS = (1, 5, 20)
REPEATS_RESIZED = 3
FULL_RES_COUNT = 20  # full-resolution baseline only for the worst case
SOURCE_IMAGE = Path("eval/data/t007_obama_2012.jpg")
RESULT_FILE = Path("eval/results/t008_timings.txt")


def extract_face_patch(app: FaceAnalysis, path: Path) -> np.ndarray:
    image = cv2.imread(str(path))
    if image is None:
        raise SystemExit(f"Could not read source image: {path}")
    faces = app.get(image)
    if not faces:
        raise SystemExit(f"No face in source image: {path}")
    face = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))
    x1, y1, x2, y2 = (int(v) for v in face.bbox)
    mx, my = int((x2 - x1) * 0.5), int((y2 - y1) * 0.5)
    return image[
        max(0, y1 - my) : min(image.shape[0], y2 + my),
        max(0, x1 - mx) : min(image.shape[1], x2 + mx),
    ].copy()


def make_mosaic(patch: np.ndarray, width: int, height: int, count: int) -> np.ndarray:
    canvas = np.full((height, width, 3), 235, dtype=np.uint8)
    cols = max(1, math.ceil(math.sqrt(count * width / height)))
    rows = max(1, math.ceil(count / cols))
    cell_w, cell_h = width // cols, height // rows
    scale = min(cell_w * 0.75 / patch.shape[1], cell_h * 0.75 / patch.shape[0], 500 / max(patch.shape[:2]))
    tile_w = max(1, int(patch.shape[1] * scale))
    tile_h = max(1, int(patch.shape[0] * scale))
    tile = cv2.resize(patch, (tile_w, tile_h), interpolation=cv2.INTER_AREA)

    index = 0
    for row in range(rows):
        for col in range(cols):
            if index >= count:
                return canvas
            x = col * cell_w + (cell_w - tile_w) // 2
            y = row * cell_h + (cell_h - tile_h) // 2
            canvas[y : y + tile_h, x : x + tile_w] = tile
            index += 1
    return canvas


def resize_copy(image: np.ndarray) -> np.ndarray:
    height, width = image.shape[:2]
    long_side = max(height, width)
    if long_side <= MAX_SIDE:
        return image
    scale = MAX_SIDE / long_side
    return cv2.resize(
        image, (round(width * scale), round(height * scale)), interpolation=cv2.INTER_AREA
    )


def timed_detection(app: FaceAnalysis, image: np.ndarray, repeats: int) -> tuple[float, int]:
    durations = []
    face_count = 0
    for _ in range(repeats):
        start = time.perf_counter()
        face_count = len(app.get(image))
        durations.append((time.perf_counter() - start) * 1000)
    return statistics.median(durations), face_count


def resolution_for_mp(megapixels: int) -> tuple[int, int]:
    width = round(math.sqrt(megapixels * 1_000_000 * 4 / 3))
    height = round(width * 3 / 4)
    return width, height


def main() -> None:
    app = FaceAnalysis(
        name=MODEL_NAME,
        providers=["CPUExecutionProvider"],
        allowed_modules=["detection", "recognition"],
    )
    app.prepare(ctx_id=-1, det_size=(640, 640))

    patch = extract_face_patch(app, SOURCE_IMAGE)
    lines = [
        f"T-008 — inference timing ({MODEL_NAME}, CPU; detection + recognition modules only)",
        f"Date: 2026-12-09; resized = median of {REPEATS_RESIZED} runs; detection + embedding only (no decode).",
        f"AD-07 resize: long side <= {MAX_SIDE} px.",
        f"Full-resolution baseline measured once for the {FULL_RES_COUNT}-face case only.",
        "",
        f"{'MP':>4} {'faces':>5} {'detected':>8} {'full ms':>9} {'resized ms':>10} {'<=10 s':>7}",
    ]

    for megapixels in RESOLUTIONS_MP:
        width, height = resolution_for_mp(megapixels)
        for count in FACE_COUNTS:
            mosaic = make_mosaic(patch, width, height, count)
            if count == FULL_RES_COUNT:
                full_ms, full_faces = timed_detection(app, mosaic, repeats=1)
                full_text = f"{full_ms:>9.0f}"
                if full_faces != count:
                    print(f"    note: full-res detected {full_faces}/{count} faces", flush=True)
            else:
                full_text = f"{'n/a':>9}"

            resized_ms, resized_faces = timed_detection(
                app, resize_copy(mosaic), repeats=REPEATS_RESIZED
            )
            ok = "yes" if resized_ms <= 10_000 else "NO"
            line = (
                f"{megapixels:>4} {count:>5} {resized_faces:>8} "
                f"{full_text} {resized_ms:>10.0f} {ok:>7}"
            )
            print(line, flush=True)
            lines.append(line)
            if resized_faces != count:
                note = f"    note: resized detected {resized_faces}/{count} faces"
                print(note, flush=True)
                lines.append(note)

    RESULT_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nSaved: {RESULT_FILE}")


if __name__ == "__main__":
    main()
