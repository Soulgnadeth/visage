"""Phase 22 exit: recognition category scope on real data (T-105).

Enrolls two temporary people from local demo media into two temporary
categories, then analyzes the same group photo (and a short clip built
from it) three ways: category A only, category B only, and all
categories. Existing gallery rows are only read. Evidence goes to
`eval/results/t105_category_scope_check.txt` (IDs/keys only).

Usage (from the repository root, with the project .venv):
    python backend/scripts/t105_category_scope_check.py
"""

import sys
from datetime import UTC, datetime
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

import cv2
from fastapi.testclient import TestClient

from app.main import create_app

RESULT_FILE = ROOT_DIR / "eval" / "results" / "t105_category_scope_check.txt"
DEMO_DIR = ROOT_DIR / "eval" / "data" / "demo"
REF_A = DEMO_DIR / "demo_ref_messi.jpg"
REF_B = DEMO_DIR / "demo_ref_mbappe.jpg"
GROUP_PHOTO = DEMO_DIR / "demo_football_trio_psg.jpg"
CATEGORY_A = "T-105 A"
CATEGORY_B = "T-105 B"
PERSON_A = "T-105 person A"
PERSON_B = "T-105 person B"


def image_bytes(path: Path) -> bytes:
    return path.read_bytes()


def clip_bytes(path: Path) -> bytes:
    """Two-second 640-wide mp4 made from one still image."""
    image = cv2.imread(str(path))
    height, width = image.shape[:2]
    scale = 640 / width
    frame = cv2.resize(
        image, (640, round(height * scale)), interpolation=cv2.INTER_AREA
    )
    output = ROOT_DIR / "eval" / "results" / "t105_trio_clip.mp4"
    writer = cv2.VideoWriter(
        str(output), cv2.VideoWriter_fourcc(*"mp4v"), 10, (640, frame.shape[0])
    )
    assert writer.isOpened()
    for _ in range(20):
        writer.write(frame)
    writer.release()
    try:
        return output.read_bytes()
    finally:
        output.unlink(missing_ok=True)


def matched_ids(body: dict) -> set[int]:
    return {
        face["person"]["id"]
        for face in body.get("faces", [])
        if face.get("person")
    }


def video_person_ids(body: dict) -> set[int]:
    return {
        row["person"]["id"]
        for row in body.get("people", [])
        if row.get("person")
    }


def main() -> int:
    started_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")
    checks: list[tuple[str, bool, str]] = []
    ids: dict[str, int] = {}
    app = create_app()

    with TestClient(app) as client:
        before_persons = client.get(
            "/api/v1/persons", params={"page_size": 1}
        ).json()["total"]
        before_categories = len(
            client.get("/api/v1/categories").json()["items"]
        )

        category_ids: list[int] = []
        person_ids: list[int] = []
        analysis_ids: list[int] = []
        video_ids: list[int] = []
        try:
            for name, bucket in ((CATEGORY_A, "a"), (CATEGORY_B, "b")):
                response = client.post(
                    "/api/v1/categories", json={"name": name}
                )
                assert response.status_code == 201, response.text
                category_ids.append(response.json()["id"])
                ids[f"cat_{bucket}"] = response.json()["key"]

            for name, key, ref, bucket in (
                (PERSON_A, ids["cat_a"], REF_A, "a"),
                (PERSON_B, ids["cat_b"], REF_B, "b"),
            ):
                response = client.post(
                    "/api/v1/persons",
                    json={"name": name, "category": key},
                )
                assert response.status_code == 201, response.text
                person_id = response.json()["id"]
                person_ids.append(person_id)
                upload = client.post(
                    f"/api/v1/persons/{person_id}/references",
                    files=[
                        (
                            "files",
                            (ref.name, image_bytes(ref), "image/jpeg"),
                        )
                    ],
                )
                assert upload.status_code == 200, upload.text
                assert len(upload.json()["accepted"]) == 1, upload.text
                ids[f"person_{bucket}"] = person_id

            group = image_bytes(GROUP_PHOTO)
            photo_a = client.post(
                "/api/v1/analyses",
                files=[("image", ("group.jpg", group, "image/jpeg"))],
                data={"category": ids["cat_a"]},
            ).json()
            photo_b = client.post(
                "/api/v1/analyses",
                files=[("image", ("group.jpg", group, "image/jpeg"))],
                data={"category": ids["cat_b"]},
            ).json()
            photo_all = client.post(
                "/api/v1/analyses",
                files=[("image", ("group.jpg", group, "image/jpeg"))],
            ).json()
            analysis_ids = [
                photo_a["id"],
                photo_b["id"],
                photo_all["id"],
            ]

            clip = clip_bytes(GROUP_PHOTO)
            video_a = client.post(
                "/api/v1/video-analyses",
                files=[("video", ("clip.mp4", clip, "video/mp4"))],
                data={"category": ids["cat_a"]},
            ).json()
            video_b = client.post(
                "/api/v1/video-analyses",
                files=[("video", ("clip.mp4", clip, "video/mp4"))],
                data={"category": ids["cat_b"]},
            ).json()
            video_ids = [video_a["id"], video_b["id"]]

            history_a = client.get(
                f"/api/v1/analyses/{photo_a['id']}"
            ).json()
            history_b = client.get(
                f"/api/v1/analyses/{photo_b['id']}"
            ).json()
            history_all = client.get(
                f"/api/v1/analyses/{photo_all['id']}"
            ).json()

            a_in_a = ids["person_a"] in matched_ids(photo_a)
            b_in_a = ids["person_b"] in matched_ids(photo_a)
            b_in_b = ids["person_b"] in matched_ids(photo_b)
            a_in_b = ids["person_a"] in matched_ids(photo_b)
            both_in_all = {
                ids["person_a"],
                ids["person_b"],
            } <= matched_ids(photo_all)
            va_a = video_person_ids(video_a)
            vb_b = video_person_ids(video_b)

            checks.extend(
                [
                    (
                        "category A photo matches only the A person",
                        a_in_a and not b_in_a,
                        f"faces={photo_a['face_count']}",
                    ),
                    (
                        "category B photo matches only the B person",
                        b_in_b and not a_in_b,
                        f"faces={photo_b['face_count']}",
                    ),
                    (
                        "all-categories photo matches both people",
                        both_in_all,
                        f"faces={photo_all['face_count']}",
                    ),
                    (
                        "scoped analyses record category_used",
                        history_a["category_used"] == ids["cat_a"]
                        and history_b["category_used"] == ids["cat_b"]
                        and history_all["category_used"] is None,
                        "",
                    ),
                    (
                        "category A video matches only the A person",
                        ids["person_a"] in va_a
                        and ids["person_b"] not in va_a,
                        f"people={len(video_a['people'])}",
                    ),
                    (
                        "category B video matches only the B person",
                        ids["person_b"] in vb_b
                        and ids["person_a"] not in vb_b,
                        f"people={len(video_b['people'])}",
                    ),
                    (
                        "videos record category_used",
                        video_a["category_used"] == ids["cat_a"]
                        and video_b["category_used"] == ids["cat_b"],
                        "",
                    ),
                ]
            )
        finally:
            for analysis_id in analysis_ids:
                client.delete(f"/api/v1/analyses/{analysis_id}")
            for video_id in video_ids:
                client.delete(f"/api/v1/video-analyses/{video_id}")
            for person_id in person_ids:
                client.delete(f"/api/v1/persons/{person_id}")
            for category_id in category_ids:
                client.delete(f"/api/v1/categories/{category_id}")

        after_persons = client.get(
            "/api/v1/persons", params={"page_size": 1}
        ).json()["total"]
        after_categories = len(
            client.get("/api/v1/categories").json()["items"]
        )
        checks.append(
            (
                "temporary data removed",
                after_persons == before_persons
                and after_categories == before_categories,
                (
                    f"persons {before_persons}->{after_persons}, "
                    f"categories {before_categories}->{after_categories}"
                ),
            )
        )

    passed = all(ok for _, ok, _ in checks)
    lines = [
        "T-105 — Category scope check (real engine, local demo media)",
        f"Run: {started_at}",
        f"Existing persons: {before_persons}",
        f"Existing categories: {before_categories}",
        "",
        "Checks:",
    ]
    for label, ok, detail in checks:
        suffix = f" ({detail})" if detail else ""
        lines.append(f"  {'PASS' if ok else 'FAIL'}  {label}{suffix}")
    lines.append("")
    lines.append(f"RESULT: {'PASS' if passed else 'FAIL'}")
    text = "\n".join(lines) + "\n"
    RESULT_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULT_FILE.write_text(text, encoding="utf-8")
    print(text)
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
