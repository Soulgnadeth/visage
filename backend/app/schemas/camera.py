"""Camera session request/response schemas (T-077; architecture §4.3)."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.core.config import settings


class CameraPersonOut(BaseModel):
    person_id: int | None = None
    name: str | None = None
    first_seen: datetime
    last_seen: datetime
    sightings: int
    best_similarity: float | None = None
    crop_url: str | None = None
    frame_url: str | None = None


class CameraFrameBox(BaseModel):
    x: int
    y: int
    w: int
    h: int
    label: str
    known: bool


class CameraFrameOut(BaseModel):
    width: int
    height: int
    boxes: list[CameraFrameBox] = Field(default_factory=list)


class CameraSessionOut(BaseModel):
    id: int
    name: str
    source: Literal["reolink", "webcam", "browser"] = "reolink"
    category_used: str | None = None
    status: str
    started_at: datetime
    ended_at: datetime | None = None
    connected: bool = False
    people: list[CameraPersonOut] = Field(default_factory=list)
    unknown_current: int = 0
    unknown_sightings: int = 0


class CameraSessionSummary(BaseModel):
    id: int
    name: str
    source: Literal["reolink", "webcam", "browser"] = "reolink"
    category_used: str | None = None
    status: str
    started_at: datetime
    ended_at: datetime | None = None
    people_count: int


class SessionCreateIn(BaseModel):
    name: str | None = Field(default=None, max_length=100)
    category: str | None = Field(default=None, max_length=100)
    source: Literal["reolink", "webcam", "browser"] = "reolink"


class CameraConfigOut(BaseModel):
    ip: str
    user: str
    password_set: bool


class CameraConfigIn(BaseModel):
    ip: str = Field(min_length=1, max_length=100)
    user: str = Field(min_length=1, max_length=100)
    password: str | None = Field(default=None, max_length=200)


class PtzIn(BaseModel):
    direction: Literal["left", "right", "up", "down"]
    action: Literal["start", "stop"] = "start"
    speed: float = Field(
        default_factory=lambda: settings.camera_ptz_speed,
        ge=0.0,
        le=1.0,
    )
