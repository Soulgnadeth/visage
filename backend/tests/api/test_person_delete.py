"""Delete reference / delete person tests (T-026; FR-012, NFR-004)."""

import io

from PIL import Image

from app.models import Analysis, Face, Person, ReferenceImage
from tests.fake_engine import one_hot_embedding


def png(size: tuple[int, int]) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, "red").save(buffer, format="PNG")
    return buffer.getvalue()


def create_person(client, name: str = "Ada Lovelace") -> dict:
    response = client.post(
        "/api/v1/persons", json={"name": name, "category": "artist"}
    )
    assert response.status_code == 201
    return response.json()


def upload(client, person_id: int, *files):
    response = client.post(
        f"/api/v1/persons/{person_id}/references",
        files=[
            ("files", (filename, data, "image/png"))
            for filename, data in files
        ],
    )
    assert response.status_code == 200
    return response.json()


def storage_paths(storage, reference: dict) -> list:
    return [
        storage.root / url.removeprefix("/media/")
        for url in (reference["image_url"], reference["thumb_url"])
    ]


def test_delete_reference_removes_row_and_files(api):
    person = create_person(api.client)
    body = upload(
        api.client,
        person["id"],
        ("one.png", png((20, 20))),
        ("two.png", png((30, 30))),
    )
    first, second = body["accepted"]
    storage = api.app.state.storage
    gone = storage_paths(storage, first)
    kept = storage_paths(storage, second)
    assert all(path.is_file() for path in gone)

    response = api.client.delete(
        f"/api/v1/persons/{person['id']}/references/{first['id']}"
    )

    assert response.status_code == 204
    assert all(not path.exists() for path in gone)
    assert all(path.is_file() for path in kept)
    detail = api.client.get(f"/api/v1/persons/{person['id']}").json()
    assert detail["reference_count"] == 1
    assert [reference["id"] for reference in detail["references"]] == [
        second["id"]
    ]
    with api.session_factory() as session:
        assert session.get(ReferenceImage, first["id"]) is None


def test_deleted_reference_no_longer_matches(api):
    person = create_person(api.client)
    body = upload(api.client, person["id"], ("one.png", png((20, 20))))
    reference = body["accepted"][0]
    gallery = api.app.state.gallery_index
    query = one_hot_embedding(0)

    with api.session_factory() as session:
        gallery.build_from_session(session, "fake_engine")
    [match] = gallery.match([query], 0.45)
    assert match.person_id == person["id"]

    api.client.delete(
        f"/api/v1/persons/{person['id']}/references/{reference['id']}"
    )

    assert gallery.is_loaded is False
    with api.session_factory() as session:
        gallery.build_from_session(session, "fake_engine")
    [match] = gallery.match([query], 0.45)
    assert match.person_id is None


def test_delete_person_cascades_rows_files_and_clears_faces(api):
    person = create_person(api.client)
    body = upload(
        api.client,
        person["id"],
        ("one.png", png((20, 20))),
        ("two.png", png((30, 30))),
    )
    storage = api.app.state.storage
    files = [
        path for accepted in body["accepted"] for path
        in storage_paths(storage, accepted)
    ]
    with api.session_factory() as session:
        analysis = Analysis(
            image_path="uploads/a.jpg",
            thumb_path="thumbs/a_a.jpg",
            original_filename="a.jpg",
            width=10,
            height=10,
            face_count=1,
            model_name="fake_engine",
            threshold_used=0.45,
            inference_ms=1,
        )
        face = Face(
            analysis=analysis,
            idx=0,
            bbox_x=0,
            bbox_y=0,
            bbox_w=5,
            bbox_h=5,
            det_score=0.9,
            embedding=b"\x00" * 2048,
            person_id=person["id"],
            similarity=0.8,
            label_status="auto_matched",
        )
        session.add(analysis)
        session.commit()
        face_id = face.id
    gallery = api.app.state.gallery_index
    with api.session_factory() as session:
        gallery.build_from_session(session, "fake_engine")

    response = api.client.delete(f"/api/v1/persons/{person['id']}")

    assert response.status_code == 204
    assert gallery.is_loaded is False
    assert all(not path.exists() for path in files)
    with api.session_factory() as session:
        assert session.get(Person, person["id"]) is None
        remaining = session.query(ReferenceImage).all()
        assert remaining == []
        face = session.get(Face, face_id)
        assert face is not None
        assert face.person_id is None
        assert session.query(Analysis).count() == 1
    assert api.client.get(f"/api/v1/persons/{person['id']}").status_code == 404


def test_delete_unknown_person_returns_404(client):
    response = client.delete("/api/v1/persons/9999")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_delete_reference_of_another_person_returns_404(client):
    first = create_person(client, "Ada Lovelace")
    second = create_person(client, "Grace Hopper")
    body = upload(client, first["id"], ("one.png", png((20, 20))))
    reference = body["accepted"][0]

    response = client.delete(
        f"/api/v1/persons/{second['id']}/references/{reference['id']}"
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"
    detail = client.get(f"/api/v1/persons/{first['id']}").json()
    assert detail["reference_count"] == 1
