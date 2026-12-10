"""Persons API tests (T-022, T-023; FR-008, FR-010, E-05)."""

from app.models import ReferenceImage


def add_reference(api, person_id: int, thumb: str, image: str) -> None:
    with api.session_factory() as session:
        session.add(
            ReferenceImage(
                person_id=person_id,
                file_path=image,
                thumb_path=thumb,
                embedding=b"\x00" * 2048,
                det_score=0.9,
                model_name="buffalo_s",
            )
        )
        session.commit()


def create_person(client, name: str, category: str = "artist") -> dict:
    response = client.post(
        "/api/v1/persons", json={"name": name, "category": category}
    )
    assert response.status_code == 201
    return response.json()


def test_create_person_returns_201(client):
    response = client.post(
        "/api/v1/persons",
        json={"name": "Ada Lovelace", "category": "artist", "notes": "note"},
    )

    assert response.status_code == 201
    body = response.json()
    assert isinstance(body["id"], int)
    assert body["name"] == "Ada Lovelace"
    assert body["category"] == "artist"
    assert body["reference_count"] == 0
    assert body["thumb_url"] is None
    assert body["created_at"]


def test_duplicate_name_is_case_insensitive(client):
    client.post(
        "/api/v1/persons",
        json={"name": "Grace Hopper", "category": "other"},
    )

    response = client.post(
        "/api/v1/persons",
        json={"name": "grace hopper", "category": "artist"},
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "DUPLICATE_NAME"


def test_invalid_category_returns_422(client):
    response = client.post(
        "/api/v1/persons",
        json={"name": "Singer", "category": "singer"},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_blank_name_returns_422(client):
    response = client.post(
        "/api/v1/persons",
        json={"name": "   ", "category": "other"},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_list_is_paged_and_sorted_by_name(client):
    for name in ("Charlie", "Alice", "Bob"):
        create_person(client, name)

    first = client.get("/api/v1/persons", params={"page_size": 2}).json()
    second = client.get(
        "/api/v1/persons", params={"page": 2, "page_size": 2}
    ).json()

    assert first["total"] == 3
    assert first["page"] == 1
    assert first["page_size"] == 2
    assert [item["name"] for item in first["items"]] == ["Alice", "Bob"]
    assert [item["name"] for item in second["items"]] == ["Charlie"]


def test_list_searches_names_case_insensitively(client):
    create_person(client, "Ada Lovelace")
    create_person(client, "Grace Hopper")

    body = client.get("/api/v1/persons", params={"query": "ada"}).json()

    assert body["total"] == 1
    assert body["items"][0]["name"] == "Ada Lovelace"


def test_list_filters_by_category(client):
    create_person(client, "Ada Lovelace", category="artist")
    create_person(client, "Lionel Messi", category="football_player")

    body = client.get(
        "/api/v1/persons", params={"category": "football_player"}
    ).json()

    assert body["total"] == 1
    assert body["items"][0]["name"] == "Lionel Messi"


def test_list_shows_reference_count_and_latest_thumbnail(api):
    person = create_person(api.client, "Ada Lovelace")
    add_reference(api, person["id"], "thumbs/r_1.jpg", "references/1/a.jpg")
    add_reference(api, person["id"], "thumbs/r_2.jpg", "references/1/b.jpg")

    body = api.client.get("/api/v1/persons").json()

    item = body["items"][0]
    assert item["reference_count"] == 2
    assert item["thumb_url"] == "/media/thumbs/r_2.jpg"


def test_get_person_detail_returns_notes_and_references(api):
    response = api.client.post(
        "/api/v1/persons",
        json={"name": "Ada Lovelace", "category": "artist", "notes": "math"},
    )
    person = response.json()
    add_reference(api, person["id"], "thumbs/r_1.jpg", "references/1/a.jpg")

    body = api.client.get(f"/api/v1/persons/{person['id']}").json()

    assert body["notes"] == "math"
    assert body["reference_count"] == 1
    assert body["thumb_url"] == "/media/thumbs/r_1.jpg"
    [reference] = body["references"]
    assert reference["image_url"] == "/media/references/1/a.jpg"
    assert reference["thumb_url"] == "/media/thumbs/r_1.jpg"


def test_unknown_person_returns_404(client):
    response = client.get("/api/v1/persons/9999")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_patch_updates_provided_fields(client):
    person = create_person(client, "Ada Lovelace", category="artist")

    body = client.patch(
        f"/api/v1/persons/{person['id']}",
        json={"name": "Ada King", "category": "other"},
    ).json()

    assert body["name"] == "Ada King"
    assert body["category"] == "other"
    listed = client.get("/api/v1/persons").json()["items"]
    assert listed[0]["name"] == "Ada King"


def test_patch_notes_only_keeps_other_fields(client):
    person = create_person(client, "Grace Hopper", category="artist")

    body = client.patch(
        f"/api/v1/persons/{person['id']}", json={"notes": "compiler"}
    ).json()

    assert body["name"] == "Grace Hopper"
    assert body["category"] == "artist"
    detail = client.get(f"/api/v1/persons/{person['id']}").json()
    assert detail["notes"] == "compiler"


def test_patch_rename_to_existing_name_returns_409(client):
    create_person(client, "Ada Lovelace")
    person = create_person(client, "Grace Hopper")

    response = client.patch(
        f"/api/v1/persons/{person['id']}", json={"name": "ada lovelace"}
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "DUPLICATE_NAME"


def test_patch_invalid_category_returns_422(client):
    person = create_person(client, "Ada Lovelace")

    response = client.patch(
        f"/api/v1/persons/{person['id']}", json={"category": "singer"}
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_patch_blank_name_returns_422(client):
    person = create_person(client, "Ada Lovelace")

    response = client.patch(
        f"/api/v1/persons/{person['id']}", json={"name": "   "}
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_patch_unknown_person_returns_404(client):
    response = client.patch(
        "/api/v1/persons/9999", json={"name": "Nobody"}
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"
