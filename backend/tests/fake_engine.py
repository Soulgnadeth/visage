"""Deterministic `FaceEngine` for tests (T-020).

Lets API tests run without the real InsightFace model: no downloads, no
inference, same output on every run.
"""

import numpy as np
from PIL import Image

from app.services.face_engine import DetectedFace, FaceEngine

EMBEDDING_SIZE = 512


def one_hot_embedding(index: int = 0) -> np.ndarray:
    """L2-normalized float32 embedding with a single non-zero component."""
    vector = np.zeros(EMBEDDING_SIZE, dtype=np.float32)
    vector[index % EMBEDDING_SIZE] = 1.0
    return vector


class FakeFaceEngine(FaceEngine):
    """Return preset faces, or one centered face by default."""

    model_name = "fake_engine"

    def __init__(self, faces: list[DetectedFace] | None = None):
        self.faces = list(faces) if faces is not None else None

    def detect_and_embed(self, image: Image.Image) -> list[DetectedFace]:
        if self.faces is not None:
            return list(self.faces)
        width, height = image.size
        size = max(1, min(width, height))
        box = ((width - size) // 2, (height - size) // 2, size, size)
        return [DetectedFace(box, 0.99, one_hot_embedding(0))]
