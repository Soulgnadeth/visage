"""Tests for default settings seeding (T-015)."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings as app_settings
from app.db.init_db import init_db
from app.db.session import make_engine
from app.models import Setting


def read_settings(bind) -> dict[str, str]:
    with Session(bind) as session:
        return {row.key: row.value for row in session.scalars(select(Setting))}


def test_init_db_seeds_default_settings(tmp_path):
    engine = make_engine(tmp_path / "seed.db")
    try:
        init_db(bind=engine)

        assert read_settings(engine) == {
            "match_threshold": "0.40",
            "max_upload_mb": str(app_settings.max_upload_mb),
            "max_faces": str(app_settings.max_faces),
        }
    finally:
        engine.dispose()


def test_init_db_keeps_existing_values_and_adds_nothing_twice(tmp_path):
    engine = make_engine(tmp_path / "seed.db")
    try:
        init_db(bind=engine)
        with Session(engine) as session:
            session.get(Setting, "match_threshold").value = "0.60"
            session.commit()

        init_db(bind=engine)

        with Session(engine) as session:
            assert session.get(Setting, "match_threshold").value == "0.60"
            count = session.scalar(select(func.count()).select_from(Setting))
            assert count == 3
    finally:
        engine.dispose()
