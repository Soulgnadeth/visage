"""Person request/response schemas (T-022, T-023)."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Category = Literal["artist", "football_player", "other"]


class PersonCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    category: Category
    notes: str | None = None


class PersonUpdate(BaseModel):
    """Partial update: only provided fields change (T-024)."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=100)
    category: Category | None = None
    notes: str | None = None


class PersonOut(BaseModel):
    """Person summary (architecture §4.3)."""

    id: int
    name: str
    category: Category
    reference_count: int = 0
    thumb_url: str | None = None
    created_at: datetime


class ReferenceOut(BaseModel):
    id: int
    image_url: str
    thumb_url: str
    created_at: datetime


class PersonDetail(PersonOut):
    notes: str | None = None
    references: list[ReferenceOut] = Field(default_factory=list)


class AcceptedReferenceOut(ReferenceOut):
    filename: str


class RejectedFileOut(BaseModel):
    filename: str
    code: str
    message: str


class ReferencesUploadResult(BaseModel):
    """Per-file results of a batch upload (T-025, architecture §4.2 #12)."""

    accepted: list[AcceptedReferenceOut]
    rejected: list[RejectedFileOut]
