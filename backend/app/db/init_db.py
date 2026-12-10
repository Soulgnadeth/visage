"""Create tables and seed default settings at startup (T-013, T-015)."""

from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app import models  # noqa: F401  (registers tables on Base.metadata)
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app.models import Setting

DEFAULT_MATCH_THRESHOLD = "0.45"


def default_settings() -> dict[str, str]:
    """Default `settings` rows; upload limits follow the `VISAGE_*` config."""
    return {
        "match_threshold": DEFAULT_MATCH_THRESHOLD,
        "max_upload_mb": str(settings.max_upload_mb),
        "max_faces": str(settings.max_faces),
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


def init_db(bind: Engine | None = None) -> None:
    """Create any missing tables and seed default settings."""
    bind = bind or engine
    Base.metadata.create_all(bind=bind)
    _seed_settings(bind)
