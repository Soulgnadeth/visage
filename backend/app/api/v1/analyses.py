"""Analyses API — upload and analyze (T-029)."""

from typing import Annotated

from fastapi import APIRouter, File, Form, Query, UploadFile, status

from app.api.deps import (
    DbSession,
    FaceEngineDep,
    GalleryIndexDep,
    StorageDep,
)
from app.models import Analysis, Face
from app.schemas.analysis import (
    AnalysisOut,
    AnalysisSummary,
    Bbox,
    FaceLabelUpdate,
    FaceOut,
    PersonBrief,
)
from app.schemas.common import Page
from app.services import analysis_service
from app.services.storage_service import StorageService

router = APIRouter(prefix="/analyses", tags=["analyses"])


def _summary(analysis: Analysis, storage: StorageService) -> AnalysisSummary:
    return AnalysisSummary(
        id=analysis.id,
        image_url=storage.url_for(analysis.image_path),
        thumb_url=(
            storage.url_for(analysis.thumb_path)
            if analysis.thumb_path
            else None
        ),
        original_filename=analysis.original_filename,
        face_count=analysis.face_count,
        category_used=analysis.category_used,
        created_at=analysis.created_at,
    )


def _face_out(face: Face) -> FaceOut:
    return FaceOut(
        id=face.id,
        bbox=Bbox(
            x=face.bbox_x,
            y=face.bbox_y,
            w=face.bbox_w,
            h=face.bbox_h,
        ),
        det_score=face.det_score,
        person=(
            PersonBrief(
                id=face.person.id,
                name=face.person.name,
                category=face.person.category,
            )
            if face.person is not None
            else None
        ),
        similarity=face.similarity,
        label_status=face.label_status,
    )


def _to_out(analysis: Analysis, storage: StorageService) -> AnalysisOut:
    faces = sorted(analysis.faces, key=lambda face: face.idx)
    return AnalysisOut(
        id=analysis.id,
        image_url=storage.url_for(analysis.image_path),
        thumb_url=(
            storage.url_for(analysis.thumb_path)
            if analysis.thumb_path
            else None
        ),
        original_filename=analysis.original_filename,
        width=analysis.width,
        height=analysis.height,
        face_count=analysis.face_count,
        faces_skipped=analysis.faces_skipped,
        model_name=analysis.model_name,
        threshold_used=analysis.threshold_used,
        category_used=analysis.category_used,
        inference_ms=analysis.inference_ms,
        created_at=analysis.created_at,
        faces=[_face_out(face) for face in faces],
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def create_analysis(
    image: Annotated[UploadFile, File()],
    db: DbSession,
    storage: StorageDep,
    engine: FaceEngineDep,
    gallery: GalleryIndexDep,
    category: Annotated[str | None, Form()] = None,
) -> AnalysisOut:
    analysis = analysis_service.analyze(
        db,
        storage,
        gallery,
        engine,
        image.file.read(),
        image.filename or "image",
        category,
    )
    return _to_out(analysis, storage)


@router.get("")
def list_analyses(
    db: DbSession,
    storage: StorageDep,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    query: str | None = None,
) -> Page[AnalysisSummary]:
    analyses, total = analysis_service.list_analyses(
        db, page=page, page_size=page_size, query=query
    )
    return Page(
        items=[_summary(analysis, storage) for analysis in analyses],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{analysis_id}")
def get_analysis(
    analysis_id: int, db: DbSession, storage: StorageDep
) -> AnalysisOut:
    return _to_out(analysis_service.get_analysis(db, analysis_id), storage)


@router.delete("/{analysis_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_analysis(
    analysis_id: int, db: DbSession, storage: StorageDep
) -> None:
    analysis_service.delete_analysis(db, storage, analysis_id)


@router.put("/{analysis_id}/faces/{face_id}/label")
def label_face(
    analysis_id: int,
    face_id: int,
    payload: FaceLabelUpdate,
    db: DbSession,
    storage: StorageDep,
    gallery: GalleryIndexDep,
) -> FaceOut:
    face = analysis_service.label_face(
        db, storage, gallery, analysis_id, face_id, payload
    )
    return _face_out(face)
