"""T-007 spike: compare ArcFace embeddings with cosine similarity.

Usage (from the repository root, with the project .venv):
    python backend/scripts/spike_t007.py SAME_1 SAME_2 DIFFERENT

SAME_1 and SAME_2 must show the same person; DIFFERENT shows someone else.
The largest face in each image is used.
"""

import sys

import cv2
import numpy as np
from insightface.app import FaceAnalysis

MODEL_NAME = "buffalo_l"


def largest_face_embedding(app: FaceAnalysis, path: str) -> np.ndarray:
    image = cv2.imread(path)
    if image is None:
        raise SystemExit(f"Could not read image: {path}")

    faces = app.get(image)
    if not faces:
        raise SystemExit(f"No face detected: {path}")

    face = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))
    print(
        f"{path}: {len(faces)} face(s); using largest "
        f"bbox=({face.bbox[0]:.0f},{face.bbox[1]:.0f},{face.bbox[2]:.0f},{face.bbox[3]:.0f}) "
        f"det_score={face.det_score:.4f}"
    )
    return face.embedding.astype(np.float32)


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def main(paths: list[str]) -> None:
    if len(paths) != 3:
        raise SystemExit("Usage: spike_t007.py SAME_1 SAME_2 DIFFERENT")

    app = FaceAnalysis(name=MODEL_NAME, providers=["CPUExecutionProvider"])
    app.prepare(ctx_id=-1, det_size=(640, 640))

    same_1, same_2, different = (largest_face_embedding(app, p) for p in paths)

    print("\nCosine similarities")
    print(f"  same person (SAME_1 vs SAME_2): {cosine_similarity(same_1, same_2):.4f}")
    print(f"  different   (SAME_1 vs DIFF):   {cosine_similarity(same_1, different):.4f}")
    print(f"  different   (SAME_2 vs DIFF):   {cosine_similarity(same_2, different):.4f}")


if __name__ == "__main__":
    main(sys.argv[1:])
