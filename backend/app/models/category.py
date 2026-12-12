"""`categories` table (T-099; Phase 21).

`key` is stable (used by `persons.category`); `name` is the editable
display label. Both are case-insensitively unique.
"""

from datetime import datetime

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, utcnow


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    key: Mapped[str] = mapped_column(
        String(collation="NOCASE"), nullable=False, unique=True
    )
    name: Mapped[str] = mapped_column(
        String(collation="NOCASE"), nullable=False, unique=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utcnow
    )
