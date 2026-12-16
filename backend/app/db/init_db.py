"""Create tables, seed defaults and run small schema upgrades (T-013)."""

import contextlib

from sqlalchemy import inspect, select, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app import models  # noqa: F401  (registers tables on Base.metadata)
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app.models import Setting
from app.services.category_service import seed_default_categories

DEFAULT_MATCH_THRESHOLD = "0.40"


def default_settings() -> dict[str, str]:
    """Default `settings` rows; upload limits follow the `VISAGE_*` config."""
    return {
        "match_threshold": DEFAULT_MATCH_THRESHOLD,
        "max_upload_mb": str(settings.max_upload_mb),
        "max_faces": str(settings.max_faces),
        "camera_ip": settings.camera_ip,
        "camera_user": settings.camera_user,
        "camera_password": settings.camera_password,
    }


def _seed_settings(bind: Engine) -> None:
    """Insert any missing default rows; existing values are never overwritten."""
    with Session(bind) as session:
        existing = set(session.scalars(select(Setting.key)))
        missing = [
            Setting(key=key, value=value)
            for key, value in default_settings().items()
            if key not in existing
        ]
        if missing:
            session.add_all(missing)
            session.commit()


def _add_missing_columns(bind: Engine) -> None:
    """Add columns introduced after the first schema of a table."""
    inspector = inspect(bind)
    tables = set(inspector.get_table_names())
    additions = []
    if "camera_sessions" in tables:
        columns = {
            column["name"]
            for column in inspector.get_columns("camera_sessions")
        }
        if "name" not in columns:
            additions.append(
                "ALTER TABLE camera_sessions ADD COLUMN name VARCHAR"
            )
        if "category_used" not in columns:
            additions.append(
                "ALTER TABLE camera_sessions "
                "ADD COLUMN category_used VARCHAR"
            )
        if "source" not in columns:
            additions.append(
                "ALTER TABLE camera_sessions "
                "ADD COLUMN source VARCHAR NOT NULL DEFAULT 'reolink'"
            )
    if "session_people" in tables:
        columns = {
            column["name"]
            for column in inspector.get_columns("session_people")
        }
        if "crop_path" not in columns:
            additions.append(
                "ALTER TABLE session_people ADD COLUMN crop_path VARCHAR"
            )
        if "frame_path" not in columns:
            additions.append(
                "ALTER TABLE session_people ADD COLUMN frame_path VARCHAR"
            )
    for table in ("analyses", "video_analyses"):
        if table not in tables:
            continue
        columns = {
            column["name"] for column in inspector.get_columns(table)
        }
        if "category_used" not in columns:
            additions.append(
                f"ALTER TABLE {table} ADD COLUMN category_used VARCHAR"
            )
        if table == "video_analyses":
            if "width" not in columns:
                additions.append(
                    "ALTER TABLE video_analyses ADD COLUMN width INTEGER"
                )
            if "height" not in columns:
                additions.append(
                    "ALTER TABLE video_analyses ADD COLUMN height INTEGER"
                )
    if additions:
        with bind.begin() as connection:
            for statement in additions:
                connection.execute(text(statement))


def _rebuild_persons_without_category_check(bind: Engine) -> None:
    """Remove the old fixed-category CHECK from `persons` (Phase 21)."""
    if bind.dialect.name != "sqlite":
        return
    with bind.connect() as connection:
        sql = connection.execute(
            text(
                "SELECT sql FROM sqlite_master "
                "WHERE type='table' AND name='persons'"
            )
        ).scalar()
    if not sql or "ck_persons_category" not in sql:
        return

    raw = bind.raw_connection()
    previous_isolation = raw.isolation_level
    raw.isolation_level = None
    cursor = raw.cursor()
    try:
        cursor.execute("PRAGMA foreign_keys=OFF")
        cursor.execute("BEGIN")
        cursor.execute(
            """
            CREATE TABLE persons_new (
                id INTEGER NOT NULL,
                name VARCHAR COLLATE NOCASE NOT NULL,
                category VARCHAR NOT NULL,
                notes VARCHAR,
                created_at DATETIME NOT NULL,
                updated_at DATETIME NOT NULL,
                PRIMARY KEY (id),
                UNIQUE (name)
            )
            """
        )
        cursor.execute(
            "INSERT INTO persons_new "
            "(id, name, category, notes, created_at, updated_at) "
            "SELECT id, name, category, notes, created_at, updated_at "
            "FROM persons"
        )
        cursor.execute("DROP TABLE persons")
        cursor.execute(
            "ALTER TABLE persons_new RENAME TO persons"
        )
        violations = cursor.execute("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise RuntimeError(
                f"persons rebuild broke foreign keys: {violations}"
            )
        cursor.execute("COMMIT")
        cursor.execute("PRAGMA foreign_keys=ON")
    except Exception:
        with contextlib.suppress(Exception):
            cursor.execute("ROLLBACK")
        with contextlib.suppress(Exception):
            cursor.execute("PRAGMA foreign_keys=ON")
        raise
    finally:
        raw.isolation_level = previous_isolation
        cursor.close()
        raw.close()


def _rebuild_camera_sessions_for_browser_source(bind: Engine) -> None:
    """Allow `source='browser'` in old tables with a narrow CHECK (Phase 29)."""
    if bind.dialect.name != "sqlite":
        return
    with bind.connect() as connection:
        sql = connection.execute(
            text(
                "SELECT sql FROM sqlite_master "
                "WHERE type='table' AND name='camera_sessions'"
            )
        ).scalar()
    if (
        not sql
        or "ck_camera_sessions_source" not in sql
        or "'browser'" in sql
    ):
        return

    raw = bind.raw_connection()
    previous_isolation = raw.isolation_level
    raw.isolation_level = None
    cursor = raw.cursor()
    try:
        cursor.execute("PRAGMA foreign_keys=OFF")
        cursor.execute("BEGIN")
        cursor.execute(
            """
            CREATE TABLE camera_sessions_new (
                id INTEGER NOT NULL,
                name VARCHAR,
                source VARCHAR NOT NULL DEFAULT 'reolink',
                category_used VARCHAR,
                started_at DATETIME NOT NULL,
                ended_at DATETIME,
                status VARCHAR NOT NULL,
                PRIMARY KEY (id),
                CONSTRAINT ck_camera_sessions_status
                    CHECK (status IN ('active', 'stopped')),
                CONSTRAINT ck_camera_sessions_source
                    CHECK (source IN ('reolink', 'webcam', 'browser'))
            )
            """
        )
        cursor.execute(
            "INSERT INTO camera_sessions_new "
            "(id, name, source, category_used, started_at, ended_at, "
            "status) "
            "SELECT id, name, source, category_used, started_at, ended_at, "
            "status FROM camera_sessions"
        )
        cursor.execute("DROP TABLE camera_sessions")
        cursor.execute(
            "ALTER TABLE camera_sessions_new RENAME TO camera_sessions"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS ix_camera_sessions_started_at "
            "ON camera_sessions (started_at)"
        )
        violations = cursor.execute("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise RuntimeError(
                "camera_sessions rebuild broke foreign keys: "
                f"{violations}"
            )
        cursor.execute("COMMIT")
        cursor.execute("PRAGMA foreign_keys=ON")
    except Exception:
        with contextlib.suppress(Exception):
            cursor.execute("ROLLBACK")
        with contextlib.suppress(Exception):
            cursor.execute("PRAGMA foreign_keys=ON")
        raise
    finally:
        raw.isolation_level = previous_isolation
        cursor.close()
        raw.close()


def init_db(bind: Engine | None = None) -> None:
    """Create any missing tables and seed defaults."""
    bind = bind or engine
    Base.metadata.create_all(bind=bind)
    _rebuild_persons_without_category_check(bind)
    seed_default_categories(bind)
    _add_missing_columns(bind)
    _rebuild_camera_sessions_for_browser_source(bind)
    _seed_settings(bind)
