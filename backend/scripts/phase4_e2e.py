"""Phase 4 exit: end-to-end run with the real `buffalo_s` model.

Enrolls one licensed portrait as a reference, analyzes a second photo of
the same person (expects a match) and a photo of someone not enrolled
(expects Unknown), all through the HTTP API with a temporary DB/storage.
Writes the evidence to `eval/results/phase4_e2e.txt`.

Usage (from the repository root, with the project .venv):
    python backend/scripts/phase4_e2e.py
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
RESULT_FILE = ROOT_DIR / "eval" / "results" / "phase4_e2e.txt"
REFERENCE = DATA_DIR / "t007_obama_2009.jpg"
SAME_PERSON = DATA_DIR / "t007_obama_2012.jpg"
STRANGER = DATA_DIR / "t007_biden_2021.jpg"


def upload_analysis(client: TestClient, name: str, path: Path) -> dict:
    response = client.post(
        "/api/v1/analyses",
        files=[("image", (name, path.read_bytes(), "image/jpeg"))],
    )
    response.raise_for_status()
    return response.json()


def describe(analysis: dict) -> list[str]:
    lines = [
        (
            f"  analysis id={analysis['id']} "
            f"faces={analysis['face_count']} "
            f"threshold={analysis['threshold_used']} "
            f"inference_ms={analysis['inference_ms']}"
        ),
    ]
    for face in analysis["faces"]:
        person = face["person"]["name"] if face["person"] else "Unknown"
        similarity = (
            f"{face['similarity']:.4f}"
            if face["similarity"] is not None
            else "n/a"
        )
        lines.append(
            f"  face bbox={face['bbox']} label={person} "
            f"status={face['label_status']} similarity={similarity}"
        )
    return lines


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        engine = make_engine(tmp_path / "e2e.db")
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
            health = client.get("/api/v1/health").json()
            person = client.post(
                "/api/v1/persons",
                json={"name": "Barack Obama", "category": "other"},
            ).json()
            reference = client.post(
                f"/api/v1/persons/{person['id']}/references",
                files=[
                    (
                        "files",
                        ("obama_2009.jpg", REFERENCE.read_bytes(), "image/jpeg"),
                    )
                ],
            ).json()
            same = upload_analysis(client, "obama_2012.jpg", SAME_PERSON)
            stranger = upload_analysis(client, "biden_2021.jpg", STRANGER)
            media_ok = (
                client.get(same["image_url"]).status_code == 200
                and client.get(same["thumb_url"]).status_code == 200
            )
        engine.dispose()

        lines = [
            "Phase 4 end-to-end run with the real model (T-028..T-035)",
            (
                f"Date: 2026-12-10; model: {health['model_name']}; "
                f"model_ready={health['model_ready']}"
            ),
            "",
            f"1) Enrolled person '{person['name']}' (id={person['id']})",
            (
                f"   reference accepted={len(reference['accepted'])} "
                f"rejected={len(reference['rejected'])}"
            ),
            "",
            "2) Analysis of the same person (obama_2012.jpg)",
            *describe(same),
            f"   media URLs load: {media_ok}",
            "",
            "3) Analysis of someone not enrolled (biden_2021.jpg)",
            *describe(stranger),
            "",
        ]
        RESULT_FILE.parent.mkdir(parents=True, exist_ok=True)
        RESULT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("\n".join(lines))
        print(f"Saved: {RESULT_FILE}")


if __name__ == "__main__":
    main()
