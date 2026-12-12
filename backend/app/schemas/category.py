"""Category schemas (T-099; Phase 21)."""

from pydantic import BaseModel, ConfigDict, Field


class CategoryOut(BaseModel):
    id: int
    key: str
    name: str
    person_count: int = 0


class CategoryList(BaseModel):
    items: list[CategoryOut]


class CategoryIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=50)
