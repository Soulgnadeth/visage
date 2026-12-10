"""Settings API (T-038; FR-018)."""

from fastapi import APIRouter

from app.api.deps import DbSession
from app.schemas.setting import SettingsOut, SettingsUpdate
from app.services import settings_service

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("")
def get_settings(db: DbSession) -> SettingsOut:
    return settings_service.get_settings(db)


@router.put("")
def update_settings(payload: SettingsUpdate, db: DbSession) -> SettingsOut:
    return settings_service.update_settings(db, payload)
