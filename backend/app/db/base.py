"""Declarative base for all models (T-013)."""

from datetime import UTC, datetime

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


def utcnow() -> datetime:
    """Timestamp default for `created_at`/`updated_at` columns (UTC)."""
    return datetime.now(UTC)
