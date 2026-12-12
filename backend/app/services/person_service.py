"""Person CRUD and reference photos (T-022 ... T-026)."""

from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import (
    ApiError,
    DuplicateNameError,
    MultipleFacesError,
    NoFaceError,
    NotFoundError,
)
from app.models import Person, ReferenceImage
from app.schemas.person import PersonCreate, PersonUpdate
from app.services import category_service
from app.services.face_engine import FaceEngine
from app.services.gallery_index import GalleryIndex
from app.services.storage_service import StorageService
from app.utils.image_utils import decode_image, make_thumbnail


@dataclass(frozen=True)
class AcceptedReference:
    filename: str
    reference: ReferenceImage


@dataclass(frozen=True)
class RejectedReference:
    filename: str
    error: ApiError


@dataclass(frozen=True)
class PersonSummaryRow:
    """A Person plus its derived list fields."""

    person: Person
    reference_count: int
    thumb_path: str | None


def create_person(db: Session, data: PersonCreate) -> Person:
    """Create a Person; a duplicate name (case-insensitive) is a 409 (E-05)."""
    category_service.ensure_category(db, data.category)
    person = Person(name=data.name, category=data.category, notes=data.notes)
    db.add(person)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise DuplicateNameError()
    db.refresh(person)
    return person


def list_persons(
    db: Session,
    query: str | None = None,
    category: str | None = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[PersonSummaryRow], int]:
    """Search/filter Persons by name, paged and sorted by name (FR-010)."""
    filters = []
    if query:
        filters.append(Person.name.ilike(f"%{query}%"))
    if category:
        filters.append(Person.category == category)

    total = db.scalar(select(func.count(Person.id)).where(*filters)) or 0
    persons = db.scalars(
        select(Person)
        .where(*filters)
        .order_by(Person.name)
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    counts, thumbs = _reference_info(db, [person.id for person in persons])
    rows = [
        PersonSummaryRow(person, counts.get(person.id, 0), thumbs.get(person.id))
        for person in persons
    ]
    return rows, total


def get_person(db: Session, person_id: int) -> Person:
    person = db.get(Person, person_id)
    if person is None:
        raise NotFoundError("ບໍ່ພົບບຸກຄົນ.")
    return person


def update_person(
    db: Session, person_id: int, data: PersonUpdate
) -> Person:
    """Apply provided fields; a conflicting name is a 409 (FR-011)."""
    person = get_person(db, person_id)
    changes = data.model_dump(exclude_unset=True)
    if changes.get("name") is not None:
        person.name = changes["name"]
    if changes.get("category") is not None:
        category_service.ensure_category(db, changes["category"])
        person.category = changes["category"]
    if "notes" in changes:
        person.notes = changes["notes"]
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise DuplicateNameError()
    db.refresh(person)
    return person


def person_summary(db: Session, person: Person) -> PersonSummaryRow:
    counts, thumbs = _reference_info(db, [person.id])
    return PersonSummaryRow(
        person, counts.get(person.id, 0), thumbs.get(person.id)
    )


def add_references(
    db: Session,
    storage: StorageService,
    gallery: GalleryIndex,
    person_id: int,
    engine: FaceEngine,
    files: list[tuple[str, bytes]],
) -> tuple[list[AcceptedReference], list[RejectedReference]]:
    """Store valid reference photos; reject files without exactly one face.

    Each file is handled independently (E-06): a rejected file never stops
    the rest of the batch (FR-009). The gallery index is invalidated when
    at least one reference was stored.
    """
    get_person(db, person_id)
    accepted: list[AcceptedReference] = []
    rejected: list[RejectedReference] = []
    for filename, data in files:
        try:
            reference = _create_reference(
                db, storage, person_id, engine, data
            )
        except ApiError as error:
            rejected.append(RejectedReference(filename, error))
        else:
            accepted.append(AcceptedReference(filename, reference))
    if accepted:
        gallery.invalidate()
    return accepted, rejected


def _create_reference(
    db: Session,
    storage: StorageService,
    person_id: int,
    engine: FaceEngine,
    data: bytes,
) -> ReferenceImage:
    image = decode_image(data)
    faces = engine.detect_and_embed(image)
    if not faces:
        raise NoFaceError()
    if len(faces) > 1:
        raise MultipleFacesError()
    face = faces[0]

    reference = ReferenceImage(
        person_id=person_id,
        file_path="",
        thumb_path="",
        embedding=face.embedding.tobytes(),
        det_score=face.det_score,
        model_name=engine.model_name,
    )
    saved: list[str] = []
    try:
        reference.file_path = storage.save_reference_image(person_id, image)
        saved.append(reference.file_path)
        thumbnail = make_thumbnail(image)
        reference.thumb_path = storage.save_reference_thumbnail(thumbnail)
        saved.append(reference.thumb_path)
        db.add(reference)
        db.commit()
    except Exception:
        db.rollback()
        storage.delete_many(saved)
        raise
    db.refresh(reference)
    return reference


def delete_reference(
    db: Session,
    storage: StorageService,
    gallery: GalleryIndex,
    person_id: int,
    reference_id: int,
) -> None:
    """Delete one reference photo and its files (FR-012, NFR-004)."""
    get_person(db, person_id)
    reference = db.get(ReferenceImage, reference_id)
    if reference is None or reference.person_id != person_id:
        raise NotFoundError("ບໍ່ພົບຮູບອ້າງອິງ.")
    paths = [reference.file_path, reference.thumb_path]
    db.delete(reference)
    db.commit()
    storage.delete_many(paths)
    gallery.invalidate()


def delete_person(
    db: Session,
    storage: StorageService,
    gallery: GalleryIndex,
    person_id: int,
) -> None:
    """Delete a Person, its references and their files (FR-012, NFR-004).

    Faces keep their rows; the DB sets their `person_id` to NULL (E-11).
    """
    person = get_person(db, person_id)
    paths = [
        path
        for reference in person.references
        for path in (reference.file_path, reference.thumb_path)
    ]
    db.delete(person)
    db.commit()
    storage.delete_many(paths)
    gallery.invalidate()


def _reference_info(
    db: Session, person_ids: list[int]
) -> tuple[dict[int, int], dict[int, str]]:
    """Reference counts and the latest thumbnail per Person."""
    if not person_ids:
        return {}, {}
    counts = dict(
        db.execute(
            select(ReferenceImage.person_id, func.count(ReferenceImage.id))
            .where(ReferenceImage.person_id.in_(person_ids))
            .group_by(ReferenceImage.person_id)
        ).all()
    )
    latest_id = (
        select(func.max(ReferenceImage.id))
        .where(ReferenceImage.person_id.in_(person_ids))
        .group_by(ReferenceImage.person_id)
        .scalar_subquery()
    )
    thumb_rows = db.execute(
        select(ReferenceImage.person_id, ReferenceImage.thumb_path).where(
            ReferenceImage.id.in_(latest_id)
        )
    ).all()
    return counts, {person_id: thumb for person_id, thumb in thumb_rows}
