"""Settings request/response schemas (T-038; FR-018)."""

from pydantic import BaseModel, Field


class SettingsOut(BaseModel):
    match_threshold: float
    max_upload_mb: int
    max_faces: int


class SettingsUpdate(BaseModel):
    match_threshold: float = Field(ge=0.0, le=1.0)
