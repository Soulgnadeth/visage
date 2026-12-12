"""Video analysis pipeline (T-072; FR-019 ... FR-021, AD-14).

Validates the upload, samples frames at 1 fps (T-071), matches each
frame against the gallery and aggregates the result per person. Only
aggregates are stored (`video_analyses` + `video_people`); no per-frame
rows. Files and rows are written in one transaction (NFR-010).
"""

import logging
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

from PIL import Image
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.errors import NotFoundError, UnsupportedMediaError
from app.models import Setting, VideoAnalysis, VideoPerson
from app.services import category_service
from app.services.face_engine import DetectedFace, FaceEngine
from app.services.gallery_index import GalleryIndex
from app.services.storage_service import VIDEO_SUFFIXES, StorageService
from app.services.video_service import (
    check_video_size,
    iter_sample_frames,
    probe_video,
)
from app.utils.image_utils import make_thumbnail

DEFAULT_MATCH_THRESHOLD = 0.40

logger = logging.getLogger("visage.video")


@dataclass
class _Aggregate:
    """Per-person result accumulated over the sampled frames."""

    frames_seen: int = 0
    best_similarity: float | None = None
    first_seen_ms: int = 0
    last_seen_ms: int = 0
    crop: Image.Image | None = None


def analyze_video(
    db: Session,
    storage: StorageService,
    gallery: GalleryIndex,
    engine: FaceEngine,
    data: bytes,
    original_filename: str,
    category: str | None = None,
) -> VideoAnalysis:
    """Sample, recognize and persist one short video (FR-019 ... FR-021)."""
    category = (category or "").strip() or None
    if category is not None:
        category_service.ensure_category(db, category)
    check_video_size(len(data), settings.max_video_mb)
    suffix = _suffix(original_filename)
    temp_path = _write_temp(data, suffix)
    try:
        meta = probe_video(temp_path, settings.max_video_seconds)
        threshold = _match_threshold(db)
        if not gallery.is_loaded:
            gallery.build_from_session(db, engine.model_name)
        aggregates, poster, frames, inference_ms = _scan(
            temp_path, engine, gallery, threshold, category
        )
        if poster is None:
            raise UnsupportedMediaError("ບໍ່ສາມາດອ່ານ frame ຈາກວິດີໂອໄດ້.")
        return _save(
            db,
            storage,
            engine,
            aggregates,
            poster,
            original_filename,
            meta.duration_ms,
            frames,
            inference_ms,
            threshold,
            category,
            data,
            suffix,
        )
    finally:
        temp_path.unlink(missing_ok=True)


def list_video_analyses(
    db: Session, page: int = 1, page_size: int = 20
) -> tuple[list[VideoAnalysis], int]:
    total = db.scalar(select(func.count(VideoAnalysis.id))) or 0
    rows = db.scalars(
        select(VideoAnalysis)
        .order_by(VideoAnalysis.created_at.desc(), VideoAnalysis.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return list(rows), total


def get_video_analysis(db: Session, video_id: int) -> VideoAnalysis:
    video = db.get(VideoAnalysis, video_id)
    if video is None:
        raise NotFoundError("ບໍ່ພົບການວິເຄາະວິດີໂອ.")
    return video


def delete_video_analysis(
    db: Session, storage: StorageService, video_id: int
) -> None:
    """Delete the rows first, then the video, poster and crop files."""
    video = get_video_analysis(db, video_id)
    paths = [
        video.video_path,
        video.thumb_path,
        *(row.crop_path for row in video.people),
    ]
    db.delete(video)
    db.commit()
    storage.delete_many(paths)


def _scan(
    path: Path,
    engine: FaceEngine,
    gallery: GalleryIndex,
    threshold: float,
    category: str | None,
) -> tuple[dict[int | None, _Aggregate], Image.Image | None, int, int]:
    aggregates: dict[int | None, _Aggregate] = {}
    poster: Image.Image | None = None
    frames = 0
    inference_ms = 0

    for sampled in iter_sample_frames(path, settings.video_sample_fps):
        frames += 1
        image = Image.fromarray(sampled.image)
        if poster is None:
            poster = make_thumbnail(image)

        started = time.perf_counter()
        faces = engine.detect_and_embed(image)[: settings.max_faces]
        matches = gallery.match(
            [face.embedding for face in faces], threshold, category
        )
        inference_ms += round((time.perf_counter() - started) * 1000)

        best_unknown: tuple[float | None, Image.Image] | None = None
        for face, match in zip(faces, matches):
            crop = image.crop(_crop_box(face))
            if match.person_id is None:
                if best_unknown is None or _better(
                    match.similarity, best_unknown[0]
                ):
                    best_unknown = (match.similarity, crop)
                continue
            _update(
                aggregates.setdefault(match.person_id, _Aggregate()),
                sampled.time_ms,
                match.similarity,
                crop,
            )
        if best_unknown is not None:
            _update(
                aggregates.setdefault(None, _Aggregate()),
                sampled.time_ms,
                best_unknown[0],
                best_unknown[1],
            )

    return aggregates, poster, frames, inference_ms


def _save(
    db: Session,
    storage: StorageService,
    engine: FaceEngine,
    aggregates: dict[int | None, _Aggregate],
    poster: Image.Image,
    original_filename: str,
    duration_ms: int,
    frames: int,
    inference_ms: int,
    threshold: float,
    category: str | None,
    data: bytes,
    suffix: str,
) -> VideoAnalysis:
    entries = sorted(
        ((pid, agg) for pid, agg in aggregates.items() if pid is not None),
        key=lambda item: (
            -item[1].frames_seen,
            -(item[1].best_similarity or 0.0),
        ),
    )
    if None in aggregates:
        entries.append((None, aggregates[None]))

    video_path = storage.save_video(data, suffix)
    saved = [video_path]
    try:
        thumb_path = storage.save_video_poster(poster)
        saved.append(thumb_path)
        video = VideoAnalysis(
            video_path=video_path,
            thumb_path=thumb_path,
            original_filename=original_filename,
            duration_ms=duration_ms,
            sampled_fps=settings.video_sample_fps,
            frames_analyzed=frames,
            model_name=engine.model_name,
            threshold_used=threshold,
            category_used=category,
            inference_ms=inference_ms,
        )
        for person_id, aggregate in entries:
            crop_path = storage.save_video_crop(aggregate.crop)
            saved.append(crop_path)
            video.people.append(
                VideoPerson(
                    person_id=person_id,
                    frames_seen=aggregate.frames_seen,
                    best_similarity=aggregate.best_similarity,
                    first_seen_ms=aggregate.first_seen_ms,
                    last_seen_ms=aggregate.last_seen_ms,
                    crop_path=crop_path,
                )
            )
        db.add(video)
        db.commit()
    except Exception:
        db.rollback()
        storage.delete_many(saved)
        raise

    db.refresh(video)
    logger.info(
        "video analysis model=%s frames=%d people=%d inference_ms=%d",
        engine.model_name,
        frames,
        len(entries),
        inference_ms,
    )
    return video


def _update(
    aggregate: _Aggregate,
    time_ms: int,
    similarity: float | None,
    crop: Image.Image,
) -> None:
    if aggregate.frames_seen == 0:
        aggregate.first_seen_ms = time_ms
    aggregate.frames_seen += 1
    aggregate.last_seen_ms = time_ms
    if similarity is not None and (
        aggregate.best_similarity is None
        or similarity > aggregate.best_similarity
    ):
        aggregate.best_similarity = similarity
        aggregate.crop = crop
    elif aggregate.crop is None:
        aggregate.crop = crop


def _better(candidate: float | None, current: float | None) -> bool:
    if candidate is None:
        return False
    return current is None or candidate > current


def _crop_box(face: DetectedFace) -> tuple[int, int, int, int]:
    x, y, width, height = face.bbox
    return (x, y, x + width, y + height)


def _suffix(filename: str) -> str:
    suffix = Path(filename).suffix.lower()
    return suffix if suffix in VIDEO_SUFFIXES else ".mp4"


def _write_temp(data: bytes, suffix: str) -> Path:
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as handle:
        handle.write(data)
    return Path(handle.name)


def _match_threshold(db: Session) -> float:
    row = db.get(Setting, "match_threshold")
    return float(row.value) if row is not None else DEFAULT_MATCH_THRESHOLD
