"""Category API: list, create, rename, delete (T-099; Phase 21)."""

from fastapi import APIRouter, status

from app.api.deps import DbSession
from app.schemas.category import CategoryIn, CategoryList, CategoryOut
from app.services import category_service

router = APIRouter(prefix="/categories", tags=["categories"])


def _out(category, count: int = 0) -> CategoryOut:
    return CategoryOut(
        id=category.id,
        key=category.key,
        name=category.name,
        person_count=count,
    )


@router.get("")
def list_categories(db: DbSession) -> CategoryList:
    return CategoryList(
        items=[
            _out(category, count)
            for category, count in category_service.list_categories(db)
        ]
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryIn, db: DbSession) -> CategoryOut:
    return _out(category_service.create_category(db, payload.name))


@router.patch("/{category_id}")
def rename_category(
    category_id: int, payload: CategoryIn, db: DbSession
) -> CategoryOut:
    return _out(
        category_service.rename_category(db, category_id, payload.name)
    )


@router.delete(
    "/{category_id}", status_code=status.HTTP_204_NO_CONTENT
)
def delete_category(category_id: int, db: DbSession) -> None:
    category_service.delete_category(db, category_id)
