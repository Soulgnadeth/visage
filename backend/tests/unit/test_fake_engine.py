"""Tests for the deterministic test engine (T-020)."""

import numpy as np
from PIL import Image

from app.services.face_engine import DetectedFace, FaceEngine
from tests.fake_engine import FakeFaceEngine, one_hot_embedding


def test_fake_engine_implements_the_interface():
    assert isinstance(FakeFaceEngine(), FaceEngine)
    assert FakeFaceEngine().model_name == "fake_engine"


def test_default_face_is_centered_and_deterministic():
    engine = FakeFaceEngine()
    image = Image.new("RGB", (200, 100))

    first = engine.detect_and_embed(image)
    second = engine.detect_and_embed(image)

    assert len(first) == len(second) == 1
    assert first[0].bbox == second[0].bbox == (50, 0, 100, 100)
    assert first[0].det_score == second[0].det_score == 0.99
    assert np.array_equal(first[0].embedding, second[0].embedding)
    assert first[0].embedding.dtype == np.float32
    assert first[0].embedding.shape == (512,)
    assert np.linalg.norm(first[0].embedding) == 1.0


def test_preset_faces_are_returned_unchanged():
    preset = [DetectedFace((1, 2, 3, 4), 0.88, one_hot_embedding(7))]
    engine = FakeFaceEngine(preset)

    detected = engine.detect_and_embed(Image.new("RGB", (10, 10)))

    assert len(detected) == 1
    assert detected[0].bbox == (1, 2, 3, 4)
    assert np.array_equal(detected[0].embedding, preset[0].embedding)
