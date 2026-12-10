"""Shared response shapes (T-023)."""

from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    """Paged list response (architecture §4.1)."""

    items: list[T]
    total: int
    page: int
    page_size: int
