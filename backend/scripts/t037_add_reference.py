"""T-037: real-model check of "Add as reference" (FR-013).

Flow: analyze a portrait with an empty gallery (face is Unknown) → create
the Person from that face with `add_as_reference` (default on) → analyze a
second photo of the same person and confirm it is recognized. Writes the
evidence to `eval/results/t037_add_reference.txt`.

Usage (from the repository root, with the project .venv):
    python backend/scripts/t037_add_reference.py
"""

import sys
import tempfile
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.db.session import get_db, make_engine
from app.main import create_app

DATA_DIR = ROOT_DIR / "eval" / "data"
RESULT_FILE = ROOT_DIR / "eval" / "results" / "t037_add_reference.txt"
SOURCE = DATA_DIR / "t007_obama_2009.jpg"
PROBE = DATA_DIR / "t007_obama_2012.jpg"


def upload_analysis(client: TestClient, name: str, path: Path) -> dict:
    response = client.post(
        "/api/v1/analyses",
        files=[("image", (name, path.read_bytes(), "image/jpeg"))],
    )
    response.raise_for_status()
    return response.json()


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        engine = make_engine(tmp_path / "t037.db")
        Base.metadata.create_all(engine)
        sessions = sessionmaker(
            bind=engine, autoflush=False, expire_on_commit=False
        )
        app = create_app(storage_dir=tmp_path / "storage")

        def override_get_db():
            session = sessions()
            try:
                yield session
            finally:
                session.close()

        app.dependency_overrides[get_db] = override_get_db

        with TestClient(app) as client:
            first = upload_analysis(client, "obama_2009.jpg", SOURCE)
            face = first["faces"][0]
            person = client.post(
                "/api/v1/persons",
                json={"name": "Barack Obama", "category": "other"},
            ).json()
            labelled = client.put(
                f"/api/v1/analyses/{first['id']}/faces/{face['id']}/label",
                json={"person_id": person["id"]},
            ).json()
            detail = client.get(f"/api/v1/persons/{person['id']}").json()
            second = upload_analysis(client, "obama_2012.jpg", PROBE)
            probe = second["faces"][0]

        engine.dispose()

        recognised = (
            probe["person"] is not None
            and probe["person"]["id"] == person["id"]
            and probe["similarity"] is not None
            and probe["similarity"] >= second["threshold_used"]
        )
        lines = [
            "T-037 — 'Add as reference' with the real model (FR-013)",
            "Date: 2026-12-10",
            "",
            "1) First analysis (empty gallery):",
            (
                f"   face status={face['label_status']} "
                f"person={face['person']} similarity={face['similarity']}"
            ),
            (
                f"   after labeling: status={labelled['label_status']} "
                f"person={labelled['person']['name']}"
            ),
            (
                f"   reference_count={detail['reference_count']} "
                f"references={len(detail['references'])}"
            ),
            "",
            "2) New photo of the same person:",
            (
                f"   threshold={second['threshold_used']} "
                f"status={probe['label_status']} "
                f"person={probe['person']['name'] if probe['person'] else None} "
                f"similarity={probe['similarity']}"
            ),
            "",
            f"Recognized from the enrolled face crop: {recognised}",
        ]
        RESULT_FILE.parent.mkdir(parents=True, exist_ok=True)
        RESULT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("\n".join(lines))
        print(f"Saved: {RESULT_FILE}")
        if not recognised:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
