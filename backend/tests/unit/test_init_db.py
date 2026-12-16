"""Tests for default settings seeding (T-015)."""

from sqlalchemy import func, inspect, select, text
from sqlalchemy.orm import Session

from app.core.config import settings as app_settings
from app.db.init_db import init_db
from app.db.session import make_engine
from app.models import Category, Person, ReferenceImage, Setting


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


def test_init_db_removes_the_old_category_check(tmp_path):
    engine = make_engine(tmp_path / "old-category.db")
    try:
        with engine.begin() as connection:
            connection.execute(
                text(
                    "CREATE TABLE persons ("
                    "id INTEGER NOT NULL PRIMARY KEY, "
                    "name VARCHAR COLLATE NOCASE NOT NULL UNIQUE, "
                    "category VARCHAR NOT NULL, "
                    "notes VARCHAR, "
                    "created_at DATETIME NOT NULL, "
                    "updated_at DATETIME NOT NULL, "
                    "CONSTRAINT ck_persons_category "
                    "CHECK (category IN "
                    "('artist', 'football_player', 'other')))"
                )
            )
            connection.execute(
                text(
                    "INSERT INTO persons "
                    "(id, name, category, notes, created_at, updated_at) "
                    "VALUES (1, 'Ada', 'artist', NULL, "
                    "'2026-12-12', '2026-12-12')"
                )
            )
            connection.execute(
                text(
                    "CREATE TABLE reference_images ("
                    "id INTEGER NOT NULL PRIMARY KEY, "
                    "person_id INTEGER NOT NULL "
                    "REFERENCES persons(id) ON DELETE CASCADE, "
                    "file_path VARCHAR NOT NULL, "
                    "thumb_path VARCHAR NOT NULL, "
                    "embedding BLOB NOT NULL, "
                    "det_score REAL NOT NULL, "
                    "model_name VARCHAR NOT NULL, "
                    "created_at DATETIME NOT NULL)"
                )
            )
            connection.execute(
                text(
                    "INSERT INTO reference_images VALUES "
                    "(1, 1, 'f.jpg', 't.jpg', X'00', 0.9, "
                    "'fake', '2026-12-12')"
                )
            )

        init_db(bind=engine)

        with Session(engine) as session:
            assert session.get(Person, 1).category == "artist"
            assert session.get(ReferenceImage, 1).person_id == 1
            assert set(session.scalars(select(Category.key))) == {
                "artist",
                "football_player",
                "other",
            }
        with engine.connect() as connection:
            sql = connection.execute(
                text(
                    "SELECT sql FROM sqlite_master "
                    "WHERE type='table' AND name='persons'"
                )
            ).scalar()
            assert "ck_persons_category" not in sql
            assert connection.execute(
                text("PRAGMA foreign_key_check")
            ).fetchall() == []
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


def test_init_db_adds_category_used_to_old_tables(tmp_path):
    engine = make_engine(tmp_path / "scope.db")
    try:
        with engine.begin() as connection:
            connection.execute(
                text("CREATE TABLE analyses (id INTEGER PRIMARY KEY)")
            )
            connection.execute(
                text(
                    "CREATE TABLE video_analyses "
                    "(id INTEGER PRIMARY KEY)"
                )
            )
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
        for table in ("analyses", "video_analyses", "camera_sessions"):
            columns = {
                column["name"]
                for column in inspect(engine).get_columns(table)
            }
            assert "category_used" in columns, table
        video_columns = {
            column["name"]
            for column in inspect(engine).get_columns("video_analyses")
        }
        assert {"width", "height"} <= video_columns
    finally:
        engine.dispose()


def test_init_db_adds_source_to_old_camera_sessions(tmp_path):
    engine = make_engine(tmp_path / "source.db")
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
            connection.execute(
                text(
                    "INSERT INTO camera_sessions "
                    "(id, started_at, ended_at, status) VALUES "
                    "(1, '2026-12-12 00:00:00', NULL, 'stopped')"
                )
            )
        init_db(bind=engine)
        with engine.connect() as connection:
            source = connection.execute(
                text("SELECT source FROM camera_sessions WHERE id = 1")
            ).scalar()
        assert source == "reolink"
    finally:
        engine.dispose()


def test_init_db_allows_browser_source_in_camera_sessions(tmp_path):
    engine = make_engine(tmp_path / "browser.db")
    try:
        with engine.begin() as connection:
            connection.execute(
                text(
                    "CREATE TABLE camera_sessions ("
                    "id INTEGER NOT NULL, name VARCHAR, "
                    "source VARCHAR NOT NULL DEFAULT 'reolink', "
                    "category_used VARCHAR, started_at DATETIME NOT NULL, "
                    "ended_at DATETIME, status VARCHAR NOT NULL, "
                    "PRIMARY KEY (id), "
                    "CONSTRAINT ck_camera_sessions_status "
                    "CHECK (status IN ('active', 'stopped')), "
                    "CONSTRAINT ck_camera_sessions_source "
                    "CHECK (source IN ('reolink', 'webcam')))"
                )
            )
            connection.execute(
                text(
                    "INSERT INTO camera_sessions "
                    "(id, name, source, started_at, status) VALUES "
                    "(1, 'Old', 'reolink', '2026-12-12 00:00:00', "
                    "'stopped')"
                )
            )
        init_db(bind=engine)
        with engine.begin() as connection:
            row = connection.execute(
                text(
                    "SELECT name, source FROM camera_sessions WHERE id = 1"
                )
            ).one()
            assert tuple(row) == ("Old", "reolink")
            connection.execute(
                text(
                    "INSERT INTO camera_sessions "
                    "(id, name, source, started_at, status) VALUES "
                    "(2, 'Page', 'browser', '2026-12-16 00:00:00', "
                    "'stopped')"
                )
            )
            sql = connection.execute(
                text(
                    "SELECT sql FROM sqlite_master "
                    "WHERE type='table' AND name='camera_sessions'"
                )
            ).scalar()
            assert "'browser'" in sql
            assert connection.execute(
                text("PRAGMA foreign_key_check")
            ).fetchall() == []
    finally:
        engine.dispose()
