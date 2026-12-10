"""T-039: API pass over tagging (T-036), add-as-reference (T-037) and
settings (T-038) working together."""

import io

import numpy as np
import pytest
from PIL import Image

from app.services.face_engine import DetectedFace, FaceEngine


def png(size: tuple[int, int] = (40, 40)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, "red").save(buffer, format="PNG")
    return buffer.getvalue()


def unit(*values: float) -> np.ndarray:
    vector = np.zeros(512, dtype=np.float32)
    vector[: len(values)] = values
    vector /= np.linalg.norm(vector)
    return vector


class SizeEmbeddingEngine(FaceEngine):
    """One face whose embedding depends on the decoded image size."""

    model_name = "fake_engine"

    def __init__(self, embeddings_by_size: dict[tuple[int, int], np.ndarray]):
        self.embeddings_by_size = embeddings_by_size

    def detect_and_embed(self, image):
        vector = self.embeddings_by_size[image.size]
        return [
            DetectedFace(
                (0, 0, image.width, image.height), 0.9, vector
            )
        ]


def create_person(client, name: str = "Ada Lovelace") -> dict:
    response = client.post(
        "/api/v1/persons", json={"name": name, "category": "artist"}
    )
    assert response.status_code == 201
    return response.json()


def analyze(client, data: bytes) -> dict:
    response = client.post(
        "/api/v1/analyses",
        files=[("image", ("photo.png", data, "image/png"))],
    )
    assert response.status_code == 201
    return response.json()


def label(client, analysis: dict, payload: dict) -> dict:
    face_id = analysis["faces"][0]["id"]
    response = client.put(
        f"/api/v1/analyses/{analysis['id']}/faces/{face_id}/label",
        json=payload,
    )
    assert response.status_code == 200
    return response.json()


def test_threshold_change_affects_only_new_analyses(api_factory):
    engine = SizeEmbeddingEngine(
        {(40, 40): unit(1.0), (60, 60): unit(0.6, 0.8)}
    )
    with api_factory(lambda: engine) as api:
        client = api.client
        person = create_person(client)
        response = client.post(
            f"/api/v1/persons/{person['id']}/references",
            files=[("files", ("ref.png", png((40, 40)), "image/png"))],
        )
        assert response.status_code == 200

        first = analyze(client, png((60, 60)))
        assert first["faces"][0]["label_status"] == "auto_matched"
        assert first["faces"][0]["similarity"] == pytest.approx(
            0.6, abs=1e-5
        )

        client.put("/api/v1/settings", json={"match_threshold": 0.7})

        second = analyze(client, png((60, 60)))
        assert second["faces"][0]["label_status"] == "auto_unknown"
        assert second["faces"][0]["similarity"] == pytest.approx(
            0.6, abs=1e-5
        )

        reloaded = client.get(f"/api/v1/analyses/{first['id']}").json()
        assert reloaded["faces"][0]["label_status"] == "auto_matched"
        assert reloaded["threshold_used"] == 0.40


def test_new_person_with_reference_is_recognized_next_time(api):
    client = api.client
    first = analyze(client, png((50, 50)))
    assert first["faces"][0]["label_status"] == "auto_unknown"

    labelled = label(
        client,
        first,
        {"new_person": {"name": "Alice", "category": "artist"}},
    )
    person = labelled["person"]
    assert labelled["label_status"] == "manual_assigned"
    detail = client.get(f"/api/v1/persons/{person['id']}").json()
    assert detail["reference_count"] == 1

    second = analyze(client, png((50, 50)))
    assert second["faces"][0]["label_status"] == "auto_matched"
    assert second["faces"][0]["person"]["id"] == person["id"]

    face_id = second["faces"][0]["id"]
    marked = client.put(
        f"/api/v1/analyses/{second['id']}/faces/{face_id}/label",
        json={"person_id": None},
    ).json()
    assert marked["label_status"] == "manual_unknown"
    assert marked["person"] is None


def test_correcting_a_match_takes_effect_without_a_reference(api):
    client = api.client
    alice = create_person(client, "Alice")
    bob = create_person(client, "Bob")
    response = client.post(
        f"/api/v1/persons/{alice['id']}/references",
        files=[("files", ("ref.png", png((50, 50)), "image/png"))],
    )
    assert response.status_code == 200
    analysis = analyze(client, png((50, 50)))
    assert analysis["faces"][0]["person"]["id"] == alice["id"]

    corrected = label(
        client,
        analysis,
        {"person_id": bob["id"], "add_as_reference": False},
    )

    assert corrected["person"]["id"] == bob["id"]
    assert corrected["label_status"] == "manual_assigned"
    reloaded = client.get(f"/api/v1/analyses/{analysis['id']}").json()
    assert reloaded["faces"][0]["person"]["id"] == bob["id"]
    bob_detail = client.get(f"/api/v1/persons/{bob['id']}").json()
    assert bob_detail["reference_count"] == 0
