"""End-to-end gallery API flow (T-027; FR-008 ... FR-012).

One fake-engine scenario walks the whole lifecycle: create → search →
enroll references → edit → recognize → delete.
"""

import io

from PIL import Image

from tests.fake_engine import one_hot_embedding


def png(size: tuple[int, int], color: str = "red") -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, color).save(buffer, format="PNG")
    return buffer.getvalue()


def create(client, name: str, category: str, notes=None) -> dict:
    response = client.post(
        "/api/v1/persons",
        json={"name": name, "category": category, "notes": notes},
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


def rebuild_and_match(api, query):
    gallery = api.app.state.gallery_index
    with api.session_factory() as session:
        gallery.build_from_session(session, "fake_engine")
    return gallery.match([query], 0.45)


def test_full_gallery_lifecycle(api):
    client = api.client

    # FR-008: create two persons with different categories.
    alice = create(client, "Alice", "artist", notes="painter")
    bob = create(client, "Bob", "football_player")
    assert alice["id"] != bob["id"]

    # FR-010: list with search and category filter.
    everyone = client.get("/api/v1/persons").json()
    assert everyone["total"] == 2
    found = client.get("/api/v1/persons", params={"query": "ali"}).json()
    assert [item["name"] for item in found["items"]] == ["Alice"]
    artists = client.get(
        "/api/v1/persons", params={"category": "artist"}
    ).json()
    assert [item["name"] for item in artists["items"]] == ["Alice"]

    # FR-009: enroll references; invalid files are rejected per file.
    response = upload(
        client,
        alice["id"],
        ("front.png", png((40, 40))),
        ("broken.png", b"not an image"),
    )
    body = response.json()
    assert [item["filename"] for item in body["accepted"]] == ["front.png"]
    assert body["rejected"][0]["code"] == "UNSUPPORTED_MEDIA"

    # FR-010: reference count, thumbnail and detail.
    listed = client.get("/api/v1/persons", params={"query": "Alice"}).json()
    alice_summary = listed["items"][0]
    assert alice_summary["reference_count"] == 1
    assert client.get(alice_summary["thumb_url"]).status_code == 200
    detail = client.get(f"/api/v1/persons/{alice['id']}").json()
    assert detail["notes"] == "painter"
    assert len(detail["references"]) == 1

    # Recognition uses the enrolled embedding; unrelated faces stay Unknown.
    [enrolled] = rebuild_and_match(api, one_hot_embedding(0))
    [stranger] = rebuild_and_match(api, one_hot_embedding(5))
    assert enrolled.person_id == alice["id"]
    assert stranger.person_id is None

    # FR-011: edit name/category.
    updated = client.patch(
        f"/api/v1/persons/{alice['id']}",
        json={"name": "Alice Smith", "category": "other"},
    ).json()
    assert updated["name"] == "Alice Smith"
    assert updated["category"] == "other"

    # FR-012: delete the reference, then the persons.
    reference_id = detail["references"][0]["id"]
    assert (
        client.delete(
            f"/api/v1/persons/{alice['id']}/references/{reference_id}"
        ).status_code
        == 204
    )
    [after_delete] = rebuild_and_match(api, one_hot_embedding(0))
    assert after_delete.person_id is None

    assert client.delete(f"/api/v1/persons/{bob['id']}").status_code == 204
    assert client.delete(f"/api/v1/persons/{alice['id']}").status_code == 204
    remaining = client.get("/api/v1/persons").json()
    assert remaining["total"] == 0
    assert remaining["items"] == []
