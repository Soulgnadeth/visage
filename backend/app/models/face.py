"""`faces` table (T-014; architecture §5.2)."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    LargeBinary,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, utcnow

if TYPE_CHECKING:
    from app.models.analysis import Analysis
    from app.models.person import Person

LABEL_STATUSES = (
    "auto_matched",
    "auto_unknown",
    "manual_assigned",
    "manual_unknown",
)


class Face(Base):
    __tablename__ = "faces"
    __table_args__ = (
        CheckConstraint(
            "label_status IN ('auto_matched', 'auto_unknown', "
            "'manual_assigned', 'manual_unknown')",
            name="ck_faces_label_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    analysis_id: Mapped[int] = mapped_column(
        ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    idx: Mapped[int] = mapped_column(Integer, nullable=False)
    bbox_x: Mapped[int] = mapped_column(Integer, nullable=False)
    bbox_y: Mapped[int] = mapped_column(Integer, nullable=False)
    bbox_w: Mapped[int] = mapped_column(Integer, nullable=False)
    bbox_h: Mapped[int] = mapped_column(Integer, nullable=False)
    det_score: Mapped[float] = mapped_column(Float, nullable=False)
    embedding: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    person_id: Mapped[int | None] = mapped_column(
        ForeignKey("persons.id", ondelete="SET NULL"), nullable=True, index=True
    )
    similarity: Mapped[float | None] = mapped_column(Float, nullable=True)
    label_status: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utcnow
    )

    analysis: Mapped["Analysis"] = relationship(back_populates="faces")
    person: Mapped["Person | None"] = relationship()
