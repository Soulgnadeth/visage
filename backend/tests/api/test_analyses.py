"""Analysis upload tests (T-029; FR-001 ... FR-007)."""

import io
import logging
from types import SimpleNamespace

from PIL import Image

from app.models import Analysis, Face
from app.services import analysis_service
from app.services.face_engine import DetectedFace, FaceEngine
from tests.fake_engine import one_hot_embedding


def png(size: tuple[int, int]) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, "red").save(buffer, format="PNG")
    return buffer.getvalue()


class MultiFaceEngine(FaceEngine):
    """Engine returning fixed boxes and one-hot embeddings."""

    model_name = "fake_engine"

    def __init__(self, boxes):
        self.boxes = boxes

    def detect_and_embed(self, image):
        return [
            DetectedFace(box, 0.9, one_hot_embedding(index))
            for index, box in enumerate(self.boxes)
        ]


def analyze(client, filename: str, data: bytes, category: str | None = None):
    form = {"category": category} if category is not None else None
    return client.post(
        "/api/v1/analyses",
        files=[("image", (filename, data, "image/png"))],
        data=form,
    )


def create_person(
    client, name: str = "Ada Lovelace", category: str = "artist"
) -> dict:
    response = client.post(
        "/api/v1/persons", json={"name": name, "category": category}
    )
    assert response.status_code == 201
    return response.json()


def add_reference(client, person: dict, filename: str = "ref.png") -> None:
    response = client.post(
        f"/api/v1/persons/{person['id']}/references",
        files=[("files", (filename, png((40, 40)), "image/png"))],
    )
    assert response.status_code == 200


def test_multi_face_image_returns_full_analysis(api_factory):
    engine = MultiFaceEngine([(0, 0, 50, 40), (50, 40, 50, 40)])
    with api_factory(lambda: engine) as api:
        response = analyze(api.client, "group.png", png((100, 80)))

        assert response.status_code == 201
        body = response.json()
        assert body["face_count"] == 2
        assert body["faces_skipped"] == 0
        assert body["width"] == 100
        assert body["height"] == 80
        assert body["original_filename"] == "group.png"
        assert body["model_name"] == "fake_engine"
        assert body["threshold_used"] == 0.40
        assert body["category_used"] is None
        assert isinstance(body["inference_ms"], int)
        assert body["thumb_url"].startswith("/media/thumbs/a_")
        assert api.client.get(body["image_url"]).status_code == 200
        assert api.client.get(body["thumb_url"]).status_code == 200

        first, second = body["faces"]
        assert first["bbox"] == {"x": 0, "y": 0, "w": 50, "h": 40}
        assert second["bbox"] == {"x": 50, "y": 40, "w": 50, "h": 40}
        assert first["label_status"] == "auto_unknown"
        assert first["person"] is None
        assert first["similarity"] is None
        assert first["det_score"] == 0.9


def test_enrolled_person_is_matched(api):
    person = create_person(api.client)
    add_reference(api.client, person)

    response = analyze(api.client, "ada.png", png((60, 60)))

    assert response.status_code == 201
    [face] = response.json()["faces"]
    assert face["label_status"] == "auto_matched"
    assert face["person"]["id"] == person["id"]
    assert face["person"]["name"] == "Ada Lovelace"
    assert face["similarity"] == 1.0


def test_category_scope_restricts_matching(api):
    artist = create_person(api.client, "Ada", "artist")
    player = create_person(api.client, "Bea", "football_player")
    add_reference(api.client, artist, "ada.png")
    add_reference(api.client, player, "bea.png")

    unscoped = analyze(api.client, "photo.png", png((60, 60))).json()
    scoped = analyze(
        api.client, "photo.png", png((60, 60)), "football_player"
    ).json()

    assert unscoped["category_used"] is None
    assert unscoped["faces"][0]["person"]["id"] == artist["id"]
    assert scoped["category_used"] == "football_player"
    assert scoped["faces"][0]["person"]["id"] == player["id"]


def test_category_scope_without_people_is_unknown(api):
    response = analyze(api.client, "photo.png", png((60, 60)), "other")

    assert response.status_code == 201
    body = response.json()
    assert body["category_used"] == "other"
    [face] = body["faces"]
    assert face["label_status"] == "auto_unknown"
    assert face["person"] is None


def test_unknown_category_is_rejected(api):
    response = analyze(api.client, "photo.png", png((60, 60)), "missing")

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert api.client.get("/api/v1/analyses").json()["total"] == 0


def test_stored_image_and_thumbnail_are_served(client):
    response = analyze(client, "photo.png", png((640, 480)))
    body = response.json()

    image = Image.open(io.BytesIO(client.get(body["image_url"]).content))
    thumbnail = Image.open(
        io.BytesIO(client.get(body["thumb_url"]).content)
    )
    assert image.size == (640, 480)
    assert thumbnail.size == (320, 240)


def test_zero_face_image_is_saved_with_no_faces(api_factory):
    with api_factory(lambda: MultiFaceEngine([])) as api:
        response = analyze(api.client, "empty.png", png((50, 50)))

        assert response.status_code == 201
        body = response.json()
        assert body["face_count"] == 0
        assert body["faces"] == []
        assert api.client.get(body["image_url"]).status_code == 200


def test_empty_gallery_labels_every_face_unknown(api_factory):
    engine = MultiFaceEngine([(0, 0, 20, 20), (20, 20, 20, 20)])
    with api_factory(lambda: engine) as api:
        body = analyze(api.client, "crowd.png", png((60, 60))).json()

        assert body["face_count"] == 2
        assert all(
            face["label_status"] == "auto_unknown" for face in body["faces"]
        )
        assert all(face["person"] is None for face in body["faces"])
        assert all(face["similarity"] is None for face in body["faces"])


def test_inference_time_is_logged_and_returned(client, caplog):
    caplog.set_level(logging.INFO, logger="visage.analysis")

    response = analyze(client, "photo.png", png((40, 40)))

    assert response.status_code == 201
    assert response.json()["inference_ms"] >= 0
    messages = [record.getMessage() for record in caplog.records]
    assert any(
        message.startswith("analysis inference")
        and "faces=1" in message
        and "inference_ms=" in message
        for message in messages
    ), messages


def test_wrong_type_returns_415(client):
    buffer = io.BytesIO()
    Image.new("RGB", (5, 5)).save(buffer, format="GIF")

    response = analyze(client, "anim.gif", buffer.getvalue())

    assert response.status_code == 415
    assert response.json()["error"]["code"] == "UNSUPPORTED_MEDIA"


def test_too_many_bytes_returns_413(client, monkeypatch):
    monkeypatch.setattr(
        analysis_service,
        "settings",
        SimpleNamespace(max_upload_mb=0, max_faces=50),
    )

    response = analyze(client, "big.png", png((20, 20)))

    assert response.status_code == 413
    assert response.json()["error"]["code"] == "FILE_TOO_LARGE"


def test_corrupted_upload_returns_415(client):
    response = analyze(client, "broken.png", b"not an image")

    assert response.status_code == 415
    assert response.json()["error"]["code"] == "UNSUPPORTED_MEDIA"


def test_history_is_newest_first_and_paged(api):
    for name in ("one.png", "two.png", "three.png"):
        assert analyze(api.client, name, png((40, 40))).status_code == 201

    first = api.client.get(
        "/api/v1/analyses", params={"page_size": 2}
    ).json()
    second = api.client.get(
        "/api/v1/analyses", params={"page": 2, "page_size": 2}
    ).json()

    assert first["total"] == 3
    assert first["page_size"] == 2
    assert [item["original_filename"] for item in first["items"]] == [
        "three.png",
        "two.png",
    ]
    assert [item["original_filename"] for item in second["items"]] == [
        "one.png"
    ]
    assert all(item["thumb_url"] for item in first["items"])


def test_get_analysis_returns_faces(api):
    created = analyze(api.client, "photo.png", png((50, 50))).json()

    response = api.client.get(f"/api/v1/analyses/{created['id']}")

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == created["id"]
    assert body["image_url"] == created["image_url"]
    assert body["thumb_url"] == created["thumb_url"]
    assert body["face_count"] == 1
    assert len(body["faces"]) == 1


def test_unknown_analysis_returns_404(client):
    response = client.get("/api/v1/analyses/9999")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_delete_analysis_removes_rows_and_files(api):
    created = analyze(api.client, "photo.png", png((60, 60))).json()
    storage = api.app.state.storage
    files = [
        storage.root / url.removeprefix("/media/")
        for url in (created["image_url"], created["thumb_url"])
    ]
    assert all(path.is_file() for path in files)
    with api.session_factory() as session:
        assert session.query(Face).count() == 1

    response = api.client.delete(f"/api/v1/analyses/{created['id']}")

    assert response.status_code == 204
    assert all(not path.exists() for path in files)
    assert api.client.get(f"/api/v1/analyses/{created['id']}").status_code == 404
    assert api.client.get("/api/v1/analyses").json()["total"] == 0
    with api.session_factory() as session:
        assert session.query(Analysis).count() == 0
        assert session.query(Face).count() == 0


def test_delete_unknown_analysis_returns_404(client):
    response = client.delete("/api/v1/analyses/9999")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_faces_are_capped_at_max_faces(api_factory, monkeypatch):
    engine = MultiFaceEngine(
        [(0, 0, 10, 10), (10, 10, 10, 10), (20, 20, 10, 10)]
    )
    monkeypatch.setattr(
        analysis_service,
        "settings",
        SimpleNamespace(max_upload_mb=10, max_faces=2),
    )
    with api_factory(lambda: engine) as api:
        response = analyze(api.client, "crowd.png", png((40, 40)))

        body = response.json()
        assert response.status_code == 201
        assert body["face_count"] == 2
        assert body["faces_skipped"] == 1
        assert len(body["faces"]) == 2
