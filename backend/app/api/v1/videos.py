"""Video analyses API — upload, list, detail and delete (T-072)."""

from typing import Annotated

from fastapi import APIRouter, File, Form, Query, UploadFile, status

from app.api.deps import (
    DbSession,
    FaceEngineDep,
    GalleryIndexDep,
    StorageDep,
)
from app.models import VideoAnalysis, VideoBox, VideoFrame, VideoPerson
from app.schemas.analysis import PersonBrief
from app.schemas.common import Page
from app.schemas.video import (
    VideoAnalysisOut,
    VideoAnalysisSummary,
    VideoBoxOut,
    VideoFrameOut,
    VideoPersonOut,
)
from app.services import video_analysis_service
from app.services.storage_service import StorageService

router = APIRouter(prefix="/video-analyses", tags=["video"])


def _summary(
    video: VideoAnalysis, storage: StorageService
) -> VideoAnalysisSummary:
    return VideoAnalysisSummary(
        id=video.id,
        thumb_url=(
            storage.url_for(video.thumb_path)
            if video.thumb_path
            else None
        ),
        original_filename=video.original_filename,
        duration_ms=video.duration_ms,
        category_used=video.category_used,
        created_at=video.created_at,
    )


def _person_out(row: VideoPerson, storage: StorageService) -> VideoPersonOut:
    return VideoPersonOut(
        person=(
            PersonBrief(
                id=row.person.id,
                name=row.person.name,
                category=row.person.category,
            )
            if row.person is not None
            else None
        ),
        frames_seen=row.frames_seen,
        best_similarity=row.best_similarity,
        first_seen_ms=row.first_seen_ms,
        last_seen_ms=row.last_seen_ms,
        crop_url=storage.url_for(row.crop_path),
    )


def _box_out(box: VideoBox) -> VideoBoxOut:
    return VideoBoxOut(
        x=box.bbox_x,
        y=box.bbox_y,
        w=box.bbox_w,
        h=box.bbox_h,
        person_id=box.person_id,
        similarity=box.similarity,
    )


def _frame_out(frame: VideoFrame) -> VideoFrameOut:
    boxes = sorted(frame.boxes, key=lambda box: box.id)
    return VideoFrameOut(
        time_ms=frame.time_ms,
        boxes=[_box_out(box) for box in boxes],
    )


def _to_out(
    video: VideoAnalysis, storage: StorageService
) -> VideoAnalysisOut:
    rows = sorted(video.people, key=lambda row: row.id)
    frames = sorted(video.frames, key=lambda frame: frame.time_ms)
    return VideoAnalysisOut(
        id=video.id,
        video_url=storage.url_for(video.video_path),
        thumb_url=(
            storage.url_for(video.thumb_path)
            if video.thumb_path
            else None
        ),
        original_filename=video.original_filename,
        duration_ms=video.duration_ms,
        width=video.width,
        height=video.height,
        sampled_fps=video.sampled_fps,
        frames_analyzed=video.frames_analyzed,
        model_name=video.model_name,
        threshold_used=video.threshold_used,
        category_used=video.category_used,
        inference_ms=video.inference_ms,
        created_at=video.created_at,
        people=[_person_out(row, storage) for row in rows],
        frames=[_frame_out(frame) for frame in frames],
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def create_video_analysis(
    video: Annotated[UploadFile, File()],
    db: DbSession,
    storage: StorageDep,
    engine: FaceEngineDep,
    gallery: GalleryIndexDep,
    category: Annotated[str | None, Form()] = None,
) -> VideoAnalysisOut:
    analysis = video_analysis_service.analyze_video(
        db,
        storage,
        gallery,
        engine,
        video.file.read(),
        video.filename or "video",
        category,
    )
    return _to_out(analysis, storage)


@router.get("")
def list_video_analyses(
    db: DbSession,
    storage: StorageDep,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    query: str | None = None,
) -> Page[VideoAnalysisSummary]:
    rows, total = video_analysis_service.list_video_analyses(
        db, page=page, page_size=page_size, query=query
    )
    return Page(
        items=[_summary(row, storage) for row in rows],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{video_id}")
def get_video_analysis(
    video_id: int, db: DbSession, storage: StorageDep
) -> VideoAnalysisOut:
    return _to_out(
        video_analysis_service.get_video_analysis(db, video_id), storage
    )


@router.delete("/{video_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_video_analysis(
    video_id: int, db: DbSession, storage: StorageDep
) -> None:
    video_analysis_service.delete_video_analysis(db, storage, video_id)
