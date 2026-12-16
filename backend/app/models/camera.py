"""`camera_sessions` and `session_people` tables (T-077; architecture §5.2).

One row per camera session plus one row per recognized person in that
session (person_id NULL after the person is deleted; `name` keeps the
snapshot). Unknown faces are never stored (AD-18).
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


class CameraSession(Base):
    __tablename__ = "camera_sessions"
    __table_args__ = (
        CheckConstraint(
            "status IN ('active', 'stopped')",
            name="ck_camera_sessions_status",
        ),
        CheckConstraint(
            "source IN ('reolink', 'webcam', 'browser')",
            name="ck_camera_sessions_source",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str | None] = mapped_column(String, nullable=True)
    source: Mapped[str] = mapped_column(
        String, nullable=False, default="reolink"
    )
    category_used: Mapped[str | None] = mapped_column(
        String, nullable=True
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utcnow, index=True
    )
    ended_at: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )
    status: Mapped[str] = mapped_column(
        String, nullable=False, default="active"
    )

    people: Mapped[list["SessionPerson"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class SessionPerson(Base):
    __tablename__ = "session_people"
    __table_args__ = (
        UniqueConstraint(
            "session_id", "person_id", name="uq_session_people_person"
        ),
        CheckConstraint(
            "sightings >= 1", name="ck_session_people_sightings"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[int] = mapped_column(
        ForeignKey("camera_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    person_id: Mapped[int | None] = mapped_column(
        ForeignKey("persons.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    name: Mapped[str | None] = mapped_column(String, nullable=True)
    first_seen: Mapped[datetime] = mapped_column(
        DateTime, nullable=False
    )
    last_seen: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    sightings: Mapped[int] = mapped_column(
        Integer, nullable=False, default=1
    )
    best_similarity: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )
    crop_path: Mapped[str | None] = mapped_column(
        String, nullable=True
    )
    frame_path: Mapped[str | None] = mapped_column(
        String, nullable=True
    )

    session: Mapped["CameraSession"] = relationship(
        back_populates="people"
    )
    person: Mapped["Person | None"] = relationship()
