"""Video analysis request/response schemas (T-072; architecture §4.3)."""

from datetime import datetime

from pydantic import BaseModel

from app.schemas.analysis import PersonBrief


class VideoPersonOut(BaseModel):
    person: PersonBrief | None = None
    frames_seen: int
    best_similarity: float | None = None
    first_seen_ms: int
    last_seen_ms: int
    crop_url: str | None = None


class VideoAnalysisSummary(BaseModel):
    """Video list item (architecture §4.2 #17)."""

    id: int
    thumb_url: str | None = None
    original_filename: str
    duration_ms: int
    category_used: str | None = None
    created_at: datetime


class VideoAnalysisOut(BaseModel):
    id: int
    video_url: str
    thumb_url: str | None = None
    original_filename: str
    duration_ms: int
    sampled_fps: int
    frames_analyzed: int
    model_name: str
    threshold_used: float
    category_used: str | None = None
    inference_ms: int
    created_at: datetime
    people: list[VideoPersonOut]
