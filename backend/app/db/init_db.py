"""Create tables and seed default settings at startup (T-013, T-015)."""

from sqlalchemy import inspect, select, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app import models  # noqa: F401  (registers tables on Base.metadata)
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app.models import Setting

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


def _add_missing_camera_columns(bind: Engine) -> None:
    """Add camera columns introduced after the first Phase 12 schema."""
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
    if additions:
        with bind.begin() as connection:
            for statement in additions:
                connection.execute(text(statement))


def init_db(bind: Engine | None = None) -> None:
    """Create any missing tables and seed default settings."""
    bind = bind or engine
    Base.metadata.create_all(bind=bind)
    _add_missing_camera_columns(bind)
    _seed_settings(bind)
