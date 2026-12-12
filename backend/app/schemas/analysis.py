"""Analysis request/response schemas (T-029, T-036; architecture §4.3)."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

LabelStatus = Literal[
    "auto_matched", "auto_unknown", "manual_assigned", "manual_unknown"
]


class NewPersonIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=100)


class FaceLabelUpdate(BaseModel):
    """Assign to an existing/new Person, or mark Unknown (T-036)."""

    person_id: int | None = None
    new_person: NewPersonIn | None = None
    add_as_reference: bool = True


class Bbox(BaseModel):
    x: int
    y: int
    w: int
    h: int


class PersonBrief(BaseModel):
    id: int
    name: str
    category: str


class FaceOut(BaseModel):
    id: int
    bbox: Bbox
    det_score: float
    person: PersonBrief | None = None
    similarity: float | None = None
    label_status: LabelStatus


class AnalysisSummary(BaseModel):
    """History list item (architecture §4.2 #3)."""

    id: int
    image_url: str
    thumb_url: str | None = None
    original_filename: str
    face_count: int
    category_used: str | None = None
    created_at: datetime


class AnalysisOut(BaseModel):
    id: int
    image_url: str
    thumb_url: str | None = None
    original_filename: str
    width: int
    height: int
    face_count: int
    faces_skipped: int = 0
    model_name: str
    threshold_used: float
    category_used: str | None = None
    inference_ms: int
    created_at: datetime
    faces: list[FaceOut]
