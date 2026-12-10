"""Face label correction tests (T-036; FR-013, FR-014, Q-05)."""

import io

from PIL import Image


def png(size: tuple[int, int] = (40, 40)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, "red").save(buffer, format="PNG")
    return buffer.getvalue()


def create_person(client, name: str = "Ada Lovelace") -> dict:
    response = client.post(
        "/api/v1/persons", json={"name": name, "category": "artist"}
    )
    assert response.status_code == 201
    return response.json()


def upload_reference(client, person_id: int) -> None:
    response = client.post(
        f"/api/v1/persons/{person_id}/references",
        files=[("files", ("ref.png", png(), "image/png"))],
    )
    assert response.status_code == 200


def analyze(client, size: tuple[int, int] = (100, 80)) -> dict:
    response = client.post(
        "/api/v1/analyses",
        files=[("image", ("photo.png", png(size), "image/png"))],
    )
    assert response.status_code == 201
    return response.json()


def label(client, analysis: dict, payload: dict):
    face_id = analysis["faces"][0]["id"]
    return client.put(
        f"/api/v1/analyses/{analysis['id']}/faces/{face_id}/label",
        json=payload,
    )


def test_assign_to_existing_person_persists(api):
    person = create_person(api.client)
    analysis = analyze(api.client)

    response = label(
        api.client,
        analysis,
        {"person_id": person["id"], "add_as_reference": False},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["label_status"] == "manual_assigned"
    assert body["person"]["id"] == person["id"]
    detail = api.client.get(f"/api/v1/analyses/{analysis['id']}").json()
    assert detail["faces"][0]["label_status"] == "manual_assigned"


def test_create_new_person_from_a_face(api):
    analysis = analyze(api.client)

    response = label(
        api.client,
        analysis,
        {
            "new_person": {"name": "Grace Hopper", "category": "other"},
            "add_as_reference": False,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["person"]["name"] == "Grace Hopper"
    assert body["person"]["category"] == "other"
    assert body["label_status"] == "manual_assigned"
    found = api.client.get(
        "/api/v1/persons", params={"query": "grace"}
    ).json()["items"]
    assert [item["name"] for item in found] == ["Grace Hopper"]


def test_create_new_person_with_duplicate_name_returns_409(api):
    create_person(api.client, "Grace Hopper")
    analysis = analyze(api.client)

    response = label(
        api.client,
        analysis,
        {"new_person": {"name": "grace hopper", "category": "other"}},
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "DUPLICATE_NAME"


def test_mark_unknown_overrides_an_automatic_match(api):
    person = create_person(api.client)
    upload_reference(api.client, person["id"])
    analysis = analyze(api.client, (60, 60))
    assert analysis["faces"][0]["label_status"] == "auto_matched"

    response = label(api.client, analysis, {"person_id": None})

    assert response.status_code == 200
    body = response.json()
    assert body["label_status"] == "manual_unknown"
    assert body["person"] is None
    detail = api.client.get(f"/api/v1/analyses/{analysis['id']}").json()
    assert detail["faces"][0]["person"] is None


def test_person_id_and_new_person_together_are_rejected(client):
    analysis = analyze(client)

    response = label(
        client,
        analysis,
        {"person_id": 1, "new_person": {"name": "X", "category": "other"}},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_face_crop_is_enrolled_as_reference_by_default(api):
    person = create_person(api.client)
    analysis = analyze(api.client)
    gallery = api.app.state.gallery_index
    gallery.build([], [])
    assert gallery.is_loaded is True

    response = label(api.client, analysis, {"person_id": person["id"]})

    assert response.status_code == 200
    assert gallery.is_loaded is False
    detail = api.client.get(f"/api/v1/persons/{person['id']}").json()
    assert detail["reference_count"] == 1
    reference = detail["references"][0]
    assert reference["image_url"].startswith(
        f"/media/references/{person['id']}/"
    )
    stored = api.client.get(reference["image_url"])
    assert stored.status_code == 200
    bbox = analysis["faces"][0]["bbox"]
    with Image.open(io.BytesIO(stored.content)) as crop:
        assert crop.size == (bbox["w"], bbox["h"])


def test_no_reference_when_add_as_reference_is_false(api):
    person = create_person(api.client)
    analysis = analyze(api.client)

    response = label(
        api.client,
        analysis,
        {"person_id": person["id"], "add_as_reference": False},
    )

    assert response.status_code == 200
    detail = api.client.get(f"/api/v1/persons/{person['id']}").json()
    assert detail["reference_count"] == 0


def test_mark_unknown_never_adds_a_reference(api):
    analysis = analyze(api.client)
    gallery = api.app.state.gallery_index
    gallery.build([], [])

    response = label(api.client, analysis, {"person_id": None})

    assert response.status_code == 200
    assert gallery.is_loaded is True


def test_face_from_another_analysis_returns_404(client):
    first = analyze(client)
    second = analyze(client)

    response = client.put(
        f"/api/v1/analyses/{second['id']}/faces/"
        f"{first['faces'][0]['id']}/label",
        json={"person_id": None},
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_unknown_person_returns_404(client):
    analysis = analyze(client)

    response = label(client, analysis, {"person_id": 9999})

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"
