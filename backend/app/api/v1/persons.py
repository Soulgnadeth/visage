"""Persons API: create (T-022), list/detail (T-023), update (T-024),
reference uploads (T-025)."""

from typing import Annotated

from fastapi import APIRouter, File, Query, UploadFile, status

from app.api.deps import (
    DbSession,
    FaceEngineDep,
    GalleryIndexDep,
    StorageDep,
)
from app.core.errors import BadRequestError
from app.schemas.common import Page
from app.schemas.person import (
    AcceptedReferenceOut,
    Category,
    PersonCreate,
    PersonDetail,
    PersonOut,
    PersonUpdate,
    ReferenceOut,
    ReferencesUploadResult,
    RejectedFileOut,
)
from app.services import person_service
from app.services.storage_service import StorageService

router = APIRouter(prefix="/persons", tags=["persons"])

MAX_REFERENCE_FILES = 10


def _summary(
    row: person_service.PersonSummaryRow, storage: StorageService
) -> PersonOut:
    person = row.person
    return PersonOut(
        id=person.id,
        name=person.name,
        category=person.category,
        reference_count=row.reference_count,
        thumb_url=(
            storage.url_for(row.thumb_path) if row.thumb_path else None
        ),
        created_at=person.created_at,
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def create_person(payload: PersonCreate, db: DbSession) -> PersonOut:
    person = person_service.create_person(db, payload)
    return PersonOut(
        id=person.id,
        name=person.name,
        category=person.category,
        reference_count=0,
        thumb_url=None,
        created_at=person.created_at,
    )


@router.get("")
def list_persons(
    db: DbSession,
    storage: StorageDep,
    query: str | None = None,
    category: Category | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Page[PersonOut]:
    rows, total = person_service.list_persons(
        db, query=query, category=category, page=page, page_size=page_size
    )
    return Page(
        items=[_summary(row, storage) for row in rows],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("/{person_id}/references")
def add_references(
    person_id: int,
    db: DbSession,
    storage: StorageDep,
    engine: FaceEngineDep,
    gallery: GalleryIndexDep,
    files: Annotated[list[UploadFile], File()],
) -> ReferencesUploadResult:
    if len(files) > MAX_REFERENCE_FILES:
        raise BadRequestError(
            f"ສູງສຸດ {MAX_REFERENCE_FILES} ໄຟລ໌ຕໍ່ຄັ້ງ."
        )
    payload = [
        (upload.filename or "upload", upload.file.read())
        for upload in files
    ]
    accepted, rejected = person_service.add_references(
        db, storage, gallery, person_id, engine, payload
    )
    return ReferencesUploadResult(
        accepted=[
            AcceptedReferenceOut(
                filename=item.filename,
                id=item.reference.id,
                image_url=storage.url_for(item.reference.file_path),
                thumb_url=storage.url_for(item.reference.thumb_path),
                created_at=item.reference.created_at,
            )
            for item in accepted
        ],
        rejected=[
            RejectedFileOut(
                filename=item.filename,
                code=item.error.code,
                message=item.error.message,
            )
            for item in rejected
        ],
    )


@router.patch("/{person_id}")
def update_person(
    person_id: int, payload: PersonUpdate, db: DbSession, storage: StorageDep
) -> PersonOut:
    person = person_service.update_person(db, person_id, payload)
    return _summary(person_service.person_summary(db, person), storage)


@router.delete(
    "/{person_id}/references/{reference_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_reference(
    person_id: int,
    reference_id: int,
    db: DbSession,
    storage: StorageDep,
    gallery: GalleryIndexDep,
) -> None:
    person_service.delete_reference(
        db, storage, gallery, person_id, reference_id
    )


@router.delete("/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_person(
    person_id: int,
    db: DbSession,
    storage: StorageDep,
    gallery: GalleryIndexDep,
) -> None:
    person_service.delete_person(db, storage, gallery, person_id)


@router.get("/{person_id}")
def get_person(
    person_id: int, db: DbSession, storage: StorageDep
) -> PersonDetail:
    person = person_service.get_person(db, person_id)
    references = sorted(person.references, key=lambda reference: reference.id)
    latest = references[-1] if references else None
    return PersonDetail(
        id=person.id,
        name=person.name,
        category=person.category,
        reference_count=len(references),
        thumb_url=storage.url_for(latest.thumb_path) if latest else None,
        created_at=person.created_at,
        notes=person.notes,
        references=[
            ReferenceOut(
                id=reference.id,
                image_url=storage.url_for(reference.file_path),
                thumb_url=storage.url_for(reference.thumb_path),
                created_at=reference.created_at,
            )
            for reference in references
        ],
    )
