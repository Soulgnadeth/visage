"""`video_analyses` and `video_people` tables (T-072; architecture §5.2).

One row per video analysis plus one aggregate row per person seen in the
clip (person_id NULL = the Unknown group). No per-frame rows are stored
(AD-14).
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, utcnow

if TYPE_CHECKING:
    from app.models.person import Person


class VideoAnalysis(Base):
    __tablename__ = "video_analyses"
    __table_args__ = (
        CheckConstraint(
            "duration_ms >= 0", name="ck_video_analyses_duration"
        ),
        CheckConstraint(
            "frames_analyzed >= 0", name="ck_video_analyses_frames"
        ),
        CheckConstraint(
            "threshold_used BETWEEN 0.0 AND 1.0",
            name="ck_video_analyses_threshold",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    video_path: Mapped[str] = mapped_column(String, nullable=False)
    thumb_path: Mapped[str] = mapped_column(String, nullable=False)
    original_filename: Mapped[str] = mapped_column(String, nullable=False)
    duration_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    sampled_fps: Mapped[int] = mapped_column(Integer, nullable=False)
    frames_analyzed: Mapped[int] = mapped_column(Integer, nullable=False)
    model_name: Mapped[str] = mapped_column(String, nullable=False)
    threshold_used: Mapped[float] = mapped_column(Float, nullable=False)
    category_used: Mapped[str | None] = mapped_column(
        String, nullable=True
    )
    inference_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utcnow, index=True
    )

    people: Mapped[list["VideoPerson"]] = relationship(
        back_populates="video_analysis",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class VideoPerson(Base):
    __tablename__ = "video_people"
    __table_args__ = (
        CheckConstraint(
            "frames_seen >= 0", name="ck_video_people_frames"
        ),
        CheckConstraint(
            "first_seen_ms >= 0 AND last_seen_ms >= 0",
            name="ck_video_people_times",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    video_analysis_id: Mapped[int] = mapped_column(
        ForeignKey("video_analyses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    person_id: Mapped[int | None] = mapped_column(
        ForeignKey("persons.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    frames_seen: Mapped[int] = mapped_column(Integer, nullable=False)
    best_similarity: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )
    first_seen_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    last_seen_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    crop_path: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utcnow
    )

    video_analysis: Mapped["VideoAnalysis"] = relationship(
        back_populates="people"
    )
    person: Mapped["Person | None"] = relationship()
