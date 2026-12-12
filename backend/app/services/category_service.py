"""Category CRUD and seeding (T-099; Phase 21).

Persons store the stable category `key`; `name` is the editable display
label. Deleting a category that is still used is a 409 (E-43).
"""

import uuid

from sqlalchemy import func, select
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import (
    CategoryInUseError,
    DuplicateCategoryError,
    InvalidInputError,
    NotFoundError,
)
from app.models import Category, Person

DEFAULT_CATEGORIES = {
    "artist": "ສິລະປິນ",
    "football_player": "ນັກກິລາບານເຕະ",
    "other": "ອື່ນໆ",
}


def seed_default_categories(bind: Engine) -> None:
    """Insert missing default categories (existing keys are untouched)."""
    with Session(bind) as db:
        existing = set(db.scalars(select(Category.key)))
        missing = [
            Category(key=key, name=name)
            for key, name in DEFAULT_CATEGORIES.items()
            if key not in existing
        ]
        if missing:
            db.add_all(missing)
            db.commit()


def list_categories(db: Session) -> list[tuple[Category, int]]:
    rows = db.execute(
        select(Category, func.count(Person.id))
        .outerjoin(Person, Person.category == Category.key)
        .group_by(Category.id)
        .order_by(Category.name)
    ).all()
    return [(category, count) for category, count in rows]


def get_category(db: Session, category_id: int) -> Category:
    category = db.get(Category, category_id)
    if category is None:
        raise NotFoundError("ບໍ່ພົບໝວດ.")
    return category


def create_category(db: Session, name: str) -> Category:
    if db.scalar(select(Category).where(Category.name == name)):
        raise DuplicateCategoryError()
    category = Category(key=_new_key(db), name=name)
    db.add(category)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise DuplicateCategoryError()
    db.refresh(category)
    return category


def rename_category(
    db: Session, category_id: int, name: str
) -> Category:
    category = get_category(db, category_id)
    duplicate = db.scalar(
        select(Category).where(
            Category.name == name, Category.id != category_id
        )
    )
    if duplicate:
        raise DuplicateCategoryError()
    category.name = name
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise DuplicateCategoryError()
    db.refresh(category)
    return category


def delete_category(db: Session, category_id: int) -> None:
    category = get_category(db, category_id)
    count = db.scalar(
        select(func.count(Person.id)).where(
            Person.category == category.key
        )
    ) or 0
    if count:
        raise CategoryInUseError(details={"person_count": count})
    db.delete(category)
    db.commit()


def ensure_category(db: Session, key: str) -> Category:
    category = db.scalar(select(Category).where(Category.key == key))
    if category is None:
        raise InvalidInputError("ບໍ່ພົບໝວດທີ່ເລືອກ.")
    return category


def _new_key(db: Session) -> str:
    while True:
        key = f"cat_{uuid.uuid4().hex[:8]}"
        if db.scalar(select(Category).where(Category.key == key)) is None:
            return key
