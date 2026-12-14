"""Analysis pipeline (T-028 ... T-032).

Upload validation (FR-002, E-10), detection, gallery matching and the
persistence of the analysis with its faces in one transaction (NFR-010).
"""

import logging
import time

from PIL import Image
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.errors import (
    DuplicateNameError,
    FileTooLargeError,
    InvalidInputError,
    NotFoundError,
)
from app.models import Analysis, Face, Person, ReferenceImage, Setting
from app.schemas.analysis import FaceLabelUpdate
from app.services import category_service, person_service
from app.services.face_engine import FaceEngine
from app.services.gallery_index import GalleryIndex
from app.services.storage_service import StorageService
from app.utils.image_utils import decode_image, make_thumbnail
from app.utils.search import LIKE_ESCAPE, like_pattern, normalize_query

BYTES_PER_MB = 1024 * 1024
DEFAULT_MATCH_THRESHOLD = 0.40

logger = logging.getLogger("visage.analysis")


def decode_upload(data: bytes) -> Image.Image:
    """Validate an upload and decode it to an upright RGB image.

    Rejections: too many bytes → 413 `FILE_TOO_LARGE`; not a decodable
    JPEG/PNG or corrupted → 415 `UNSUPPORTED_MEDIA`; oversized pixels →
    422 `IMAGE_TOO_LARGE_PIXELS`.
    """
    limit = settings.max_upload_mb * BYTES_PER_MB
    if len(data) > limit:
        raise FileTooLargeError(
            f"ໄຟລ໌ໃຫຍ່ເກີນຂີດຈຳກັດ {settings.max_upload_mb} MB."
        )
    return decode_image(data)


def analyze(
    db: Session,
    storage: StorageService,
    gallery: GalleryIndex,
    engine: FaceEngine,
    data: bytes,
    original_filename: str,
    category: str | None = None,
) -> Analysis:
    """Detect, match and save an Analysis with its faces (FR-001 ... FR-007).

    The image file is saved before the DB commit; on failure the file is
    removed again so no orphans remain (NFR-010). `category` restricts
    matching to one category (FR-037).
    """
    image = decode_upload(data)
    category = (category or "").strip() or None
    if category is not None:
        category_service.ensure_category(db, category)

    started = time.perf_counter()
    all_faces = engine.detect_and_embed(image)
    detected = all_faces[: settings.max_faces]
    faces_skipped = len(all_faces) - len(detected)
    inference_ms = round((time.perf_counter() - started) * 1000)
    logger.info(
        "analysis inference model=%s faces=%d inference_ms=%d",
        engine.model_name,
        len(detected),
        inference_ms,
    )

    threshold = _match_threshold(db)
    if not gallery.is_loaded:
        gallery.build_from_session(db, engine.model_name)
    matches = gallery.match(
        [face.embedding for face in detected], threshold, category
    )

    image_path = storage.save_analysis_image(image)
    saved = [image_path]
    try:
        thumb_path = storage.save_analysis_thumbnail(make_thumbnail(image))
        saved.append(thumb_path)
    except Exception:
        storage.delete_many(saved)
        raise

    analysis = Analysis(
        image_path=image_path,
        thumb_path=thumb_path,
        original_filename=original_filename,
        width=image.width,
        height=image.height,
        face_count=len(detected),
        faces_skipped=faces_skipped,
        model_name=engine.model_name,
        threshold_used=threshold,
        category_used=category,
        inference_ms=inference_ms,
    )
    for index, (face, match) in enumerate(zip(detected, matches)):
        x, y, w, h = face.bbox
        analysis.faces.append(
            Face(
                idx=index,
                bbox_x=x,
                bbox_y=y,
                bbox_w=w,
                bbox_h=h,
                det_score=face.det_score,
                embedding=face.embedding.tobytes(),
                person_id=match.person_id,
                similarity=match.similarity,
                label_status=(
                    "auto_matched"
                    if match.person_id is not None
                    else "auto_unknown"
                ),
            )
        )
    db.add(analysis)
    try:
        db.commit()
    except Exception:
        db.rollback()
        storage.delete_many(saved)
        raise
    db.refresh(analysis)
    return analysis


def list_analyses(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    query: str | None = None,
) -> tuple[list[Analysis], int]:
    """History, newest first (FR-015); optional filename search (FR-046)."""
    search = normalize_query(query)
    filters = []
    if search is not None:
        filters.append(
            Analysis.original_filename.ilike(
                like_pattern(search), escape=LIKE_ESCAPE
            )
        )
    total = db.scalar(
        select(func.count(Analysis.id)).where(*filters)
    ) or 0
    analyses = db.scalars(
        select(Analysis)
        .where(*filters)
        .order_by(Analysis.created_at.desc(), Analysis.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return list(analyses), total


def get_analysis(db: Session, analysis_id: int) -> Analysis:
    analysis = db.get(Analysis, analysis_id)
    if analysis is None:
        raise NotFoundError("ບໍ່ພົບການວິເຄາະ.")
    return analysis


def delete_analysis(
    db: Session, storage: StorageService, analysis_id: int
) -> None:
    """Delete an Analysis, its faces and their files (FR-017, NFR-004)."""
    analysis = get_analysis(db, analysis_id)
    paths = [analysis.image_path]
    if analysis.thumb_path:
        paths.append(analysis.thumb_path)
    db.delete(analysis)
    db.commit()
    storage.delete_many(paths)


def label_face(
    db: Session,
    storage: StorageService,
    gallery: GalleryIndex,
    analysis_id: int,
    face_id: int,
    update: FaceLabelUpdate,
) -> Face:
    """Assign, correct or mark Unknown one face (FR-013, FR-014, Q-05)."""
    get_analysis(db, analysis_id)
    face = db.get(Face, face_id)
    if face is None or face.analysis_id != analysis_id:
        raise NotFoundError("ບໍ່ພົບໜ້າ.")
    if update.person_id is not None and update.new_person is not None:
        raise InvalidInputError(
            "ໃຊ້ຢ່າງໃດຢ່າງໜຶ່ງ: person_id ຫຼື new_person, ບໍ່ໃຊ້ທັງສອງ."
        )

    if update.new_person is not None:
        category_service.ensure_category(
            db, update.new_person.category
        )
        person = Person(
            name=update.new_person.name,
            category=update.new_person.category,
        )
        db.add(person)
        try:
            db.flush()
        except IntegrityError:
            db.rollback()
            raise DuplicateNameError()
    elif update.person_id is not None:
        person = person_service.get_person(db, update.person_id)
    else:
        person = None

    if person is None:
        face.person_id = None
        face.label_status = "manual_unknown"
    else:
        face.person_id = person.id
        face.label_status = "manual_assigned"

    saved: list[str] = []
    try:
        if person is not None and update.add_as_reference:
            saved = _save_face_reference(db, storage, person, face)
        db.commit()
    except Exception:
        db.rollback()
        storage.delete_many(saved)
        raise
    db.refresh(face)
    if saved:
        gallery.invalidate()
    return face


def _save_face_reference(
    db: Session,
    storage: StorageService,
    person: Person,
    face: Face,
) -> list[str]:
    """Crop the face from the stored image and enroll it as a reference."""
    source = Image.open(storage.root / face.analysis.image_path)
    x, y, w, h = face.bbox_x, face.bbox_y, face.bbox_w, face.bbox_h
    crop = source.crop((x, y, x + w, y + h))
    saved = [storage.save_reference_image(person.id, crop)]
    saved.append(storage.save_reference_thumbnail(make_thumbnail(crop)))
    db.add(
        ReferenceImage(
            person_id=person.id,
            file_path=saved[0],
            thumb_path=saved[1],
            embedding=face.embedding,
            det_score=face.det_score,
            model_name=face.analysis.model_name,
        )
    )
    return saved


def _match_threshold(db: Session) -> float:
    """Threshold for new analyses comes from the `settings` table (FR-018)."""
    row = db.get(Setting, "match_threshold")
    return float(row.value) if row is not None else DEFAULT_MATCH_THRESHOLD
