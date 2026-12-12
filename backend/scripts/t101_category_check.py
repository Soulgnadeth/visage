"""Phase 21 exit: maintainable categories on real data (T-101).

Creates a temporary category and person, renames the category, checks the
delete block (409 in use), then removes the person and the category.
Existing persons/categories are only read. Evidence goes to
`eval/results/t101_category_check.txt` (counts and keys only).

Usage (from the repository root, with the project .venv):
    python backend/scripts/t101_category_check.py
"""

import sys
from datetime import UTC, datetime
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient

from app.main import create_app

RESULT_FILE = ROOT_DIR / "eval" / "results" / "t101_category_check.txt"
TEMP_NAME = "T-101 temp"
RENAMED = "T-101 renamed"
PERSON_NAME = "T-101 person"


def main() -> int:
    started_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")
    checks: list[tuple[str, bool, str]] = []
    app = create_app()

    with TestClient(app) as client:
        before_persons = client.get(
            "/api/v1/persons", params={"page_size": 1}
        ).json()["total"]
        seeded = client.get("/api/v1/categories").json()["items"]
        seeded_keys = {item["key"] for item in seeded}

        created = client.post(
            "/api/v1/categories", json={"name": TEMP_NAME}
        )
        category = created.json()
        category_id = category.get("id")
        person_id = None
        try:
            person = client.post(
                "/api/v1/persons",
                json={"name": PERSON_NAME, "category": category["key"]},
            )
            person_id = person.json().get("id")

            renamed = client.patch(
                f"/api/v1/categories/{category_id}",
                json={"name": RENAMED},
            )
            person_after = client.get(
                f"/api/v1/persons/{person_id}"
            ).json()

            blocked = client.delete(
                f"/api/v1/categories/{category_id}"
            )
            blocked_body = blocked.json()
            deleted_person = client.delete(
                f"/api/v1/persons/{person_id}"
            )
            person_id = None
            deleted_category = client.delete(
                f"/api/v1/categories/{category_id}"
            )
            category_id = None
            remaining = client.get("/api/v1/categories").json()["items"]
            after_persons = client.get(
                "/api/v1/persons", params={"page_size": 1}
            ).json()["total"]
        finally:
            if person_id is not None:
                client.delete(f"/api/v1/persons/{person_id}")
            if category_id is not None:
                client.delete(f"/api/v1/categories/{category_id}")

    checks.extend(
        [
            (
                "seeded categories present",
                seeded_keys >= {"artist", "football_player", "other"},
                f"keys={sorted(seeded_keys)}",
            ),
            (
                "create category",
                created.status_code == 201
                and category["key"].startswith("cat_"),
                f"key={category.get('key')}",
            ),
            (
                "person uses the new category key",
                person.status_code == 201
                and person.json()["category"] == category["key"],
                "",
            ),
            (
                "rename changes display name only",
                renamed.status_code == 200
                and renamed.json()["name"] == RENAMED
                and person_after["category"] == category["key"],
                "",
            ),
            (
                "delete in use is blocked",
                blocked.status_code == 409
                and blocked_body["error"]["code"] == "CATEGORY_IN_USE"
                and blocked_body["error"]["details"]["person_count"] == 1,
                "",
            ),
            (
                "delete person and category",
                deleted_person.status_code == 204
                and deleted_category.status_code == 204,
                "",
            ),
            (
                "temporary data removed",
                not any(
                    item["key"] == category["key"] for item in remaining
                )
                and after_persons == before_persons,
                f"persons {before_persons} -> {after_persons}",
            ),
        ]
    )

    passed = all(ok for _, ok, _ in checks)
    lines = [
        "T-101 — Category maintenance check",
        f"Run: {started_at}",
        f"Existing persons: {before_persons}",
        f"Categories after cleanup: {len(remaining)}",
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
