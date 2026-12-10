"""Settings service (T-038; FR-018)."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings as app_settings
from app.models import Setting
from app.schemas.setting import SettingsOut, SettingsUpdate

MATCH_THRESHOLD_KEY = "match_threshold"


def _read(db: Session) -> dict[str, str]:
    return {row.key: row.value for row in db.scalars(select(Setting))}


def get_settings(db: Session) -> SettingsOut:
    values = _read(db)
    return SettingsOut(
        match_threshold=float(values.get(MATCH_THRESHOLD_KEY, "0.40")),
        max_upload_mb=int(
            values.get("max_upload_mb", app_settings.max_upload_mb)
        ),
        max_faces=int(values.get("max_faces", app_settings.max_faces)),
    )


def update_settings(db: Session, data: SettingsUpdate) -> SettingsOut:
    """Change the threshold; only future analyses use it (E-12)."""
    row = db.get(Setting, MATCH_THRESHOLD_KEY)
    if row is None:
        db.add(Setting(key=MATCH_THRESHOLD_KEY, value=str(data.match_threshold)))
    else:
        row.value = str(data.match_threshold)
    db.commit()
    return get_settings(db)
