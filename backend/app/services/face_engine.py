"""FaceEngine interface and the InsightFace implementation (T-018).

AD-02 keeps the engine behind an interface so it can be swapped (NFR-009);
AD-13 loads only the detection and recognition modules. Detection runs on
the ≤ 1600 px copy (AD-07); boxes are returned in original-image pixels.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass

import numpy as np
from PIL import Image

from app.utils.image_utils import resize_for_detection


@dataclass(frozen=True)
class DetectedFace:
    """One detected face: integer box (x, y, w, h) in original pixels."""

    bbox: tuple[int, int, int, int]
    det_score: float
    embedding: np.ndarray


class FaceEngine(ABC):
    """Detect faces and produce 512-d embeddings in one pass."""

    model_name: str

    @abstractmethod
    def detect_and_embed(self, image: Image.Image) -> list[DetectedFace]:
        """Return detected faces for an upright RGB image."""


class InsightFaceEngine(FaceEngine):
    """InsightFace `buffalo_s` on ONNX Runtime CPU (AD-01, AD-13)."""

    def __init__(self, model_name: str = "buffalo_s"):
        from insightface.app import FaceAnalysis

        self.model_name = model_name
        self._app = FaceAnalysis(
            name=model_name,
            providers=["CPUExecutionProvider"],
            allowed_modules=["detection", "recognition"],
        )
        self._app.prepare(ctx_id=-1, det_size=(640, 640))

    def detect_and_embed(self, image: Image.Image) -> list[DetectedFace]:
        width, height = image.size
        detect_image, scale = resize_for_detection(image)
        bgr = np.ascontiguousarray(np.asarray(detect_image)[:, :, ::-1])

        detected = []
        for face in self._app.get(bgr):
            x1, y1, x2, y2 = (value / scale for value in face.bbox)
            x = max(0, round(x1))
            y = max(0, round(y1))
            right = min(width, round(x2))
            bottom = min(height, round(y2))
            bbox = (x, y, max(1, right - x), max(1, bottom - y))
            embedding = np.asarray(face.normed_embedding, dtype=np.float32)
            detected.append(
                DetectedFace(bbox, float(face.det_score), embedding)
            )
        return detected
