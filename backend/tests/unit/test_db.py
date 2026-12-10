"""Tests for the DB engine, pragmas and session (T-013, AD-11)."""

from sqlalchemy import text

from app.db.init_db import init_db
from app.db.session import get_db, make_engine


def test_sqlite_pragmas_are_applied(tmp_path):
    engine = make_engine(tmp_path / "test.db")
    try:
        with engine.connect() as connection:
            foreign_keys = connection.exec_driver_sql("PRAGMA foreign_keys")
            journal_mode = connection.exec_driver_sql("PRAGMA journal_mode")
            assert foreign_keys.scalar() == 1
            assert journal_mode.scalar() == "wal"
    finally:
        engine.dispose()


def test_init_db_creates_the_database_file(tmp_path):
    db_file = tmp_path / "created.db"
    engine = make_engine(db_file)
    try:
        init_db(bind=engine)
        assert db_file.exists()
    finally:
        engine.dispose()


def test_get_db_yields_a_working_session():
    generator = get_db()
    db = next(generator)
    try:
        assert db.execute(text("SELECT 1")).scalar() == 1
    finally:
        generator.close()
