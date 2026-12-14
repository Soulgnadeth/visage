"""`video_analyses` and `video_people` tables (T-072; architecture §5.2).

One row per video analysis plus one aggregate row per person seen in the
clip (person_id NULL = the Unknown group). Per-sampled-frame face boxes
live in `video_frames` / `video_boxes` (AD-28); no frame images are stored.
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
    UniqueConstraint,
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
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)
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
    frames: Mapped[list["VideoFrame"]] = relationship(
        back_populates="video_analysis",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="VideoFrame.time_ms",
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


class VideoFrame(Base):
    __tablename__ = "video_frames"
    __table_args__ = (
        UniqueConstraint(
            "video_analysis_id", "time_ms", name="uq_video_frames_time"
        ),
        CheckConstraint("time_ms >= 0", name="ck_video_frames_time"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    video_analysis_id: Mapped[int] = mapped_column(
        ForeignKey("video_analyses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    time_ms: Mapped[int] = mapped_column(Integer, nullable=False)

    video_analysis: Mapped["VideoAnalysis"] = relationship(
        back_populates="frames"
    )
    boxes: Mapped[list["VideoBox"]] = relationship(
        back_populates="frame",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class VideoBox(Base):
    __tablename__ = "video_boxes"
    __table_args__ = (
        CheckConstraint(
            "bbox_w >= 1 AND bbox_h >= 1", name="ck_video_boxes_size"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    frame_id: Mapped[int] = mapped_column(
        ForeignKey("video_frames.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    person_id: Mapped[int | None] = mapped_column(
        ForeignKey("persons.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    bbox_x: Mapped[int] = mapped_column(Integer, nullable=False)
    bbox_y: Mapped[int] = mapped_column(Integer, nullable=False)
    bbox_w: Mapped[int] = mapped_column(Integer, nullable=False)
    bbox_h: Mapped[int] = mapped_column(Integer, nullable=False)
    similarity: Mapped[float | None] = mapped_column(Float, nullable=True)

    frame: Mapped["VideoFrame"] = relationship(back_populates="boxes")
    person: Mapped["Person | None"] = relationship()
