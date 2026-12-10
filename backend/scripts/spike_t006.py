"""T-006 spike: load the InsightFace model and inspect face detections.

Usage (from the repository root, with the project .venv):
    python backend/scripts/spike_t006.py                 # load model only
    python backend/scripts/spike_t006.py IMAGE [IMAGE...]  # detect faces

Prints each face's bounding box in original-image pixels, detector score and
embedding dimension. Expected embedding dimension: 512.
"""

import sys

import cv2
from insightface.app import FaceAnalysis

MODEL_NAME = "buffalo_l"
EXPECTED_EMBEDDING_DIM = 512


def main(paths: list[str]) -> None:
    app = FaceAnalysis(name=MODEL_NAME, providers=["CPUExecutionProvider"])
    app.prepare(ctx_id=-1, det_size=(640, 640))
    print(f"Model loaded: {MODEL_NAME} (det_size 640x640, CPU)")

    if not paths:
        print("No images given; model load check only.")
        return

    for path in paths:
        image = cv2.imread(path)
        if image is None:
            print(f"\n{path}: could not read image")
            continue

        faces = app.get(image)
        print(f"\n{path}: {len(faces)} face(s)")
        for index, face in enumerate(faces, start=1):
            x1, y1, x2, y2 = (int(v) for v in face.bbox)
            dim = face.embedding.shape[0]
            status = "OK" if dim == EXPECTED_EMBEDDING_DIM else "UNEXPECTED"
            print(
                f"  face {index}: bbox=({x1},{y1},{x2},{y2}) "
                f"det_score={face.det_score:.4f} embedding_dim={dim} ({status})"
            )


if __name__ == "__main__":
    main(sys.argv[1:])
