"""Tests for default settings seeding (T-015)."""

from sqlalchemy import func, inspect, select, text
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

        saved = read_settings(engine)
        assert saved["match_threshold"] == "0.40"
        assert saved["max_upload_mb"] == str(app_settings.max_upload_mb)
        assert saved["max_faces"] == str(app_settings.max_faces)
        assert {
            "camera_ip",
            "camera_user",
            "camera_password",
        } <= saved.keys()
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
            assert count == 6
    finally:
        engine.dispose()


def test_init_db_adds_camera_name_to_an_old_table(tmp_path):
    engine = make_engine(tmp_path / "old.db")
    try:
        with engine.begin() as connection:
            connection.execute(
                text(
                    "CREATE TABLE camera_sessions ("
                    "id INTEGER PRIMARY KEY, "
                    "started_at DATETIME NOT NULL, "
                    "ended_at DATETIME, "
                    "status TEXT NOT NULL)"
                )
            )
        init_db(bind=engine)
        columns = {
            column["name"]
            for column in inspect(engine).get_columns("camera_sessions")
        }
        assert "name" in columns
    finally:
        engine.dispose()
