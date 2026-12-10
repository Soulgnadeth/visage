"""Reference upload tests (T-025; FR-009, Q-04, E-06)."""

import io

from PIL import Image

from app.services.face_engine import DetectedFace, FaceEngine
from tests.fake_engine import one_hot_embedding


def png(size: tuple[int, int], color: str = "red") -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, color).save(buffer, format="PNG")
    return buffer.getvalue()


class FaceCountEngine(FaceEngine):
    """Scripted engine: face count per decoded image size."""

    model_name = "fake_engine"

    def __init__(self, counts: dict[tuple[int, int], int]):
        self.counts = counts

    def detect_and_embed(self, image):
        count = self.counts.get(image.size, 0)
        return [
            DetectedFace(
                (0, 0, image.width, image.height), 0.9, one_hot_embedding(i)
            )
            for i in range(count)
        ]


def create_person(client, name: str = "Ada Lovelace") -> dict:
    response = client.post(
        "/api/v1/persons", json={"name": name, "category": "artist"}
    )
    assert response.status_code == 201
    return response.json()


def upload(client, person_id: int, *files):
    return client.post(
        f"/api/v1/persons/{person_id}/references",
        files=[
            ("files", (filename, data, "image/png"))
            for filename, data in files
        ],
    )


def test_valid_reference_is_saved_with_working_urls(api):
    person = create_person(api.client)

    response = upload(api.client, person["id"], ("ada.png", png((40, 30))))

    assert response.status_code == 200
    body = response.json()
    assert body["rejected"] == []
    [accepted] = body["accepted"]
    assert accepted["filename"] == "ada.png"
    assert accepted["image_url"].startswith(
        f"/media/references/{person['id']}/"
    )
    assert accepted["thumb_url"].startswith("/media/thumbs/r_")

    assert api.client.get(accepted["image_url"]).status_code == 200
    assert api.client.get(accepted["thumb_url"]).status_code == 200
    detail = api.client.get(f"/api/v1/persons/{person['id']}").json()
    assert detail["reference_count"] == 1


def test_mixed_batch_saves_valid_files_and_rejects_bad_ones(api_factory):
    engine = FaceCountEngine({(20, 20): 0, (30, 30): 2, (40, 40): 1})
    with api_factory(lambda: engine) as api:
        person = create_person(api.client)

        response = upload(
            api.client,
            person["id"],
            ("none.png", png((20, 20))),
            ("two.png", png((30, 30))),
            ("one.png", png((40, 40))),
        )

        assert response.status_code == 200
        body = response.json()
        assert [item["filename"] for item in body["accepted"]] == [
            "one.png"
        ]
        rejected = {item["filename"]: item for item in body["rejected"]}
        assert rejected["none.png"]["code"] == "NO_FACE"
        assert rejected["two.png"]["code"] == "MULTIPLE_FACES"
        detail = api.client.get(f"/api/v1/persons/{person['id']}").json()
        assert detail["reference_count"] == 1


def test_corrupted_file_is_rejected_without_stopping_the_batch(client):
    person = create_person(client)

    response = upload(
        client,
        person["id"],
        ("broken.png", b"not an image"),
        ("valid.png", png((40, 40))),
    )

    body = response.json()
    [rejected] = body["rejected"]
    assert rejected["filename"] == "broken.png"
    assert rejected["code"] == "UNSUPPORTED_MEDIA"
    assert [item["filename"] for item in body["accepted"]] == ["valid.png"]


def test_gallery_is_invalidated_only_when_a_reference_is_added(api):
    person = create_person(api.client)
    gallery = api.app.state.gallery_index
    gallery.build([], [])
    assert gallery.is_loaded is True

    upload(api.client, person["id"], ("broken.png", b"not an image"))
    assert gallery.is_loaded is True

    upload(api.client, person["id"], ("valid.png", png((40, 40))))
    assert gallery.is_loaded is False


def test_more_than_ten_files_is_a_bad_request(client):
    person = create_person(client)
    files = [(f"photo{i}.png", png((20, 20))) for i in range(11)]

    response = upload(client, person["id"], *files)

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "BAD_REQUEST"


def test_upload_to_unknown_person_returns_404(client):
    response = upload(client, 9999, ("photo.png", png((20, 20))))

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"
