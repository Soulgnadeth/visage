"""`analyses` table (T-014; architecture §5.2)."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, utcnow

if TYPE_CHECKING:
    from app.models.face import Face


class Analysis(Base):
    __tablename__ = "analyses"
    __table_args__ = (
        CheckConstraint("face_count >= 0", name="ck_analyses_face_count"),
        CheckConstraint(
            "faces_skipped >= 0", name="ck_analyses_faces_skipped"
        ),
        CheckConstraint(
            "threshold_used BETWEEN 0.0 AND 1.0",
            name="ck_analyses_threshold_used",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    image_path: Mapped[str] = mapped_column(String, nullable=False)
    thumb_path: Mapped[str] = mapped_column(String, nullable=False)
    original_filename: Mapped[str] = mapped_column(String, nullable=False)
    width: Mapped[int] = mapped_column(Integer, nullable=False)
    height: Mapped[int] = mapped_column(Integer, nullable=False)
    face_count: Mapped[int] = mapped_column(Integer, nullable=False)
    faces_skipped: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )
    model_name: Mapped[str] = mapped_column(String, nullable=False)
    threshold_used: Mapped[float] = mapped_column(Float, nullable=False)
    category_used: Mapped[str | None] = mapped_column(
        String, nullable=True
    )
    inference_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utcnow, index=True
    )

    faces: Mapped[list["Face"]] = relationship(
        back_populates="analysis",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
