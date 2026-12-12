"""Category API tests (T-099; Phase 21)."""


def categories(client) -> dict[str, dict]:
    response = client.get("/api/v1/categories")
    assert response.status_code == 200
    return {item["key"]: item for item in response.json()["items"]}


def test_lists_seeded_categories(api):
    items = categories(api.client)

    assert set(items) == {"artist", "football_player", "other"}
    assert items["artist"]["name"] == "ສິລະປິນ"
    assert items["football_player"]["name"] == "ນັກກິລາບານເຕະ"
    assert items["other"]["name"] == "ອື່ນໆ"
    assert all(item["person_count"] == 0 for item in items.values())


def test_create_category_generates_a_key(api):
    response = api.client.post(
        "/api/v1/categories", json={"name": "Musician"}
    )

    assert response.status_code == 201
    body = response.json()
    assert body["key"].startswith("cat_")
    assert body["name"] == "Musician"
    assert body["person_count"] == 0
    assert "Musician" in {item["name"] for item in categories(api.client).values()}


def test_duplicate_category_name_is_rejected(api):
    api.client.post("/api/v1/categories", json={"name": "Musician"})

    response = api.client.post(
        "/api/v1/categories", json={"name": "MUSICIAN"}
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "DUPLICATE_CATEGORY"


def test_rename_changes_the_display_name_only(api):
    client = api.client
    person = client.post(
        "/api/v1/persons", json={"name": "Ada", "category": "artist"}
    ).json()
    category = categories(client)["artist"]

    response = client.patch(
        f"/api/v1/categories/{category['id']}", json={"name": "Painter"}
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Painter"
    assert (
        client.get(f"/api/v1/persons/{person['id']}").json()["category"]
        == "artist"
    )
    assert categories(client)["artist"]["name"] == "Painter"


def test_rename_to_an_existing_name_is_rejected(api):
    client = api.client
    category = categories(client)["artist"]

    response = client.patch(
        f"/api/v1/categories/{category['id']}",
        json={"name": "ນັກກິລາບານເຕະ"},
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "DUPLICATE_CATEGORY"


def test_delete_unused_category_and_block_when_in_use(api):
    client = api.client
    created = client.post(
        "/api/v1/categories", json={"name": "Temp"}
    ).json()
    assert client.delete(
        f"/api/v1/categories/{created['id']}"
    ).status_code == 204

    client.post(
        "/api/v1/persons", json={"name": "Ada", "category": "artist"}
    )
    artist = categories(client)["artist"]
    response = client.delete(f"/api/v1/categories/{artist['id']}")

    assert response.status_code == 409
    error = response.json()["error"]
    assert error["code"] == "CATEGORY_IN_USE"
    assert error["details"]["person_count"] == 1


def test_person_requires_an_existing_category(api):
    client = api.client
    response = client.post(
        "/api/v1/persons", json={"name": "Ada", "category": "missing"}
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"

    person = client.post(
        "/api/v1/persons", json={"name": "Ada", "category": "artist"}
    ).json()
    response = client.patch(
        f"/api/v1/persons/{person['id']}",
        json={"category": "missing"},
    )
    assert response.status_code == 422


def test_person_can_use_a_new_category(api):
    client = api.client
    created = client.post(
        "/api/v1/categories", json={"name": "Musician"}
    ).json()

    person = client.post(
        "/api/v1/persons",
        json={"name": "Mozart", "category": created["key"]},
    )

    assert person.status_code == 201
    assert person.json()["category"] == created["key"]
