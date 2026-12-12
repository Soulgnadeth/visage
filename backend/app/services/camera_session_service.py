"""Live camera sessions: worker thread, recognition and MJPEG (T-077).

`CameraSessionManager` owns the single active session: it opens the RTSP
stream, samples the latest frame every
`VISAGE_CAMERA_DETECT_INTERVAL_SECONDS`, matches against the gallery and
upserts one `session_people` row per recognized person. Unknown faces are
counted in memory only and never persisted (AD-18).
"""

import contextlib
import csv
import io
import logging
import threading
import time
from collections.abc import Callable
from datetime import UTC, datetime

from PIL import Image
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings
from app.core.errors import (
    CameraUnavailableError,
    NotFoundError,
    SessionActiveError,
)
from app.db.session import SessionLocal
from app.models import CameraSession, Person, SessionPerson, Setting
from app.services import camera_config_service, category_service
from app.services.camera_service import (
    CameraStream,
    OnvifPtzClient,
    build_rtsp_url,
)
from app.services.face_engine import FaceEngine
from app.services.gallery_index import GalleryIndex
from app.services.storage_service import StorageService

logger = logging.getLogger("visage.camera")

DEFAULT_MATCH_THRESHOLD = 0.40


class CameraSessionManager:
    """One worker thread, one camera stream and one active session."""

    def __init__(
        self,
        *,
        stream_factory: Callable[[str], CameraStream] | None = None,
        ptz_factory: (
            Callable[[str, int, str, str], OnvifPtzClient] | None
        ) = None,
        connect_timeout: float = 10.0,
    ) -> None:
        self._stream_factory = stream_factory or self._default_stream
        self._ptz_factory = ptz_factory or self._default_ptz
        self._connect_timeout = connect_timeout
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None
        self._stream: CameraStream | None = None
        self._ptz: OnvifPtzClient | None = None
        self._session_id: int | None = None
        self._session_factory: Callable[[], Session] | None = None
        self._engine: FaceEngine | None = None
        self._gallery: GalleryIndex | None = None
        self._storage: StorageService | None = None
        self._threshold = DEFAULT_MATCH_THRESHOLD
        self._category: str | None = None
        self._unknown_current = 0
        self._unknown_sightings = 0

    def _default_stream(self, url: str) -> CameraStream:
        return CameraStream(url, jpeg_width=settings.camera_jpeg_width)

    def _default_ptz(
        self, host: str, port: int, user: str, password: str
    ) -> OnvifPtzClient:
        return OnvifPtzClient(host, port, user, password)

    def _ensure_idle(self, db: Session) -> None:
        if self._session_id is not None:
            raise SessionActiveError()
        active = db.scalar(
            select(CameraSession)
            .where(CameraSession.status == "active")
            .limit(1)
        )
        if active is not None:
            raise SessionActiveError()

    def _open_camera(
        self, db: Session, engine: FaceEngine, gallery: GalleryIndex
    ) -> tuple[CameraStream, OnvifPtzClient]:
        config = camera_config_service.get_config(db)
        if not camera_config_service.is_configured(config):
            raise CameraUnavailableError(
                "ກຳນົດ IP ແລະ ຊື່ຜູ້ໃຊ້ກ້ອງກ່ອນເລີ່ມ session."
            )
        url = build_rtsp_url(
            config.ip,
            settings.camera_rtsp_port,
            config.user,
            config.password,
            settings.camera_rtsp_path,
        )
        stream = self._stream_factory(url)
        stream.start()
        if not self._wait_for_frames(stream):
            stream.stop()
            raise CameraUnavailableError(
                "ບໍ່ໄດ້ຮັບ frame ຈາກກ້ອງ."
            )
        try:
            ptz = self._ptz_factory(
                config.ip,
                settings.camera_onvif_port,
                config.user,
                config.password,
            )
        except CameraUnavailableError:
            stream.stop()
            raise
        if not gallery.is_loaded:
            gallery.build_from_session(db, engine.model_name)
        return stream, ptz

    def _attach(
        self,
        db: Session,
        stream: CameraStream,
        ptz: OnvifPtzClient,
        engine: FaceEngine,
        gallery: GalleryIndex,
        storage: StorageService,
        session: CameraSession,
    ) -> None:
        self._session_id = session.id
        self._stream = stream
        self._ptz = ptz
        self._engine = engine
        self._gallery = gallery
        self._storage = storage
        self._threshold = _match_threshold(db)
        self._category = session.category_used
        self._unknown_current = 0
        self._unknown_sightings = 0
        self._session_factory = sessionmaker(
            bind=db.get_bind(),
            autoflush=False,
            expire_on_commit=False,
        )
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._run, name="camera-session", daemon=True
        )
        self._thread.start()
        logger.info("camera session %s started", session.id)

    def start(
        self,
        db: Session,
        engine: FaceEngine,
        gallery: GalleryIndex,
        storage: StorageService,
        name: str | None = None,
        category: str | None = None,
    ) -> CameraSession:
        """Open the camera, create the session row and start the worker."""
        with self._lock:
            self._ensure_idle(db)
            category = (category or "").strip() or None
            if category is not None:
                category_service.ensure_category(db, category)
            stream, ptz = self._open_camera(db, engine, gallery)
            session = CameraSession(status="active", category_used=category)
            try:
                db.add(session)
                db.flush()
                cleaned = (name or "").strip()
                session.name = cleaned or f"Session #{session.id}"
                db.commit()
                db.refresh(session)
            except SQLAlchemyError:
                db.rollback()
                stream.stop()
                ptz.close()
                raise
            try:
                self._attach(
                    db, stream, ptz, engine, gallery, storage, session
                )
            except Exception:
                session.status = "stopped"
                session.ended_at = datetime.now(UTC)
                db.commit()
                stream.stop()
                ptz.close()
                raise
            return session

    def continue_session(
        self,
        db: Session,
        engine: FaceEngine,
        gallery: GalleryIndex,
        storage: StorageService,
        session_id: int,
    ) -> CameraSession:
        """Reopen a stopped session (same id and name)."""
        with self._lock:
            self._ensure_idle(db)
            session = db.get(CameraSession, session_id)
            if session is None:
                raise NotFoundError("ບໍ່ພົບ session ກ້ອງ.")
            stream, ptz = self._open_camera(db, engine, gallery)
            session.status = "active"
            session.ended_at = None
            if not session.name:
                session.name = f"Session #{session.id}"
            try:
                db.commit()
                db.refresh(session)
            except SQLAlchemyError:
                db.rollback()
                stream.stop()
                ptz.close()
                raise
            try:
                self._attach(
                    db, stream, ptz, engine, gallery, storage, session
                )
            except Exception:
                session.status = "stopped"
                session.ended_at = datetime.now(UTC)
                db.commit()
                stream.stop()
                ptz.close()
                raise
            return session

    def delete(
        self,
        db: Session,
        storage: StorageService,
        session_id: int,
    ) -> None:
        """Delete a stopped session, its people rows and their crops."""
        with self._lock:
            if self._session_id == session_id:
                raise SessionActiveError()
            session = db.get(CameraSession, session_id)
            if session is None:
                raise NotFoundError("ບໍ່ພົບ session ກ້ອງ.")
            if session.status == "active":
                raise SessionActiveError()
            paths = [
                path
                for row in session.people
                for path in (row.crop_path, row.frame_path)
                if path
            ]
            db.delete(session)
            db.commit()
        storage.delete_many(paths)

    def history(
        self, db: Session, page: int = 1, page_size: int = 20
    ) -> tuple[list[tuple[CameraSession, int]], int]:
        total = db.scalar(select(func.count(CameraSession.id))) or 0
        rows = db.execute(
            select(CameraSession, func.count(SessionPerson.id))
            .outerjoin(
                SessionPerson,
                SessionPerson.session_id == CameraSession.id,
            )
            .group_by(CameraSession.id)
            .order_by(
                CameraSession.started_at.desc(),
                CameraSession.id.desc(),
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).all()
        return [(session, count) for session, count in rows], total

    def stop(self, db: Session, session_id: int) -> CameraSession:
        """Stop the worker and PTZ, release the camera and mark the row."""
        with self._lock:
            session = db.get(CameraSession, session_id)
            if session is None:
                raise NotFoundError("ບໍ່ພົບ session ກ້ອງ.")
            if session.status != "active":
                return session
            owned = self._session_id == session_id
            if owned:
                self._stop_event.set()
                stream = self._stream
                ptz = self._ptz
                thread = self._thread
            else:
                stream = None
                ptz = None
                thread = None
        if ptz is not None:
            with contextlib.suppress(CameraUnavailableError, RuntimeError):
                ptz.stop()
            ptz.close()
        if stream is not None:
            stream.stop()
        if thread is not None:
            thread.join(timeout=5.0)
        session = db.get(CameraSession, session_id)
        if session is not None and session.status == "active":
            session.status = "stopped"
            session.ended_at = datetime.now(UTC)
            db.commit()
            db.refresh(session)
        with self._lock:
            if owned:
                self._session_id = None
                self._stream = None
                self._ptz = None
                self._thread = None
                self._session_factory = None
                self._category = None
                self._unknown_current = 0
                self._unknown_sightings = 0
        return session

    def status(self, db: Session) -> CameraSession | None:
        return db.scalar(
            select(CameraSession)
            .where(CameraSession.status == "active")
            .order_by(CameraSession.id.desc())
            .limit(1)
        )

    def info(self, session_id: int, status: str) -> tuple[bool, int, int]:
        """Return (connected, unknown_current, unknown_sightings)."""
        with self._lock:
            if status == "active" and self._session_id == session_id:
                stream = self._stream
                return (
                    bool(stream is not None and stream.connected),
                    self._unknown_current,
                    self._unknown_sightings,
                )
        return False, 0, 0

    def ptz(self, direction: str, action: str, speed: float) -> None:
        with self._lock:
            ptz = self._ptz
            if ptz is None or self._session_id is None:
                raise NotFoundError(
                    "ບໍ່ມີ session ກ້ອງທີ່ກຳລັງເຮັດວຽກ."
                )
        try:
            ptz.ptz(direction, action, speed)
        except RuntimeError as exc:
            raise CameraUnavailableError(
                "ບໍ່ສາມາດຄວບຄຸມກ້ອງໄດ້."
            ) from exc

    def has_active_stream(self) -> bool:
        with self._lock:
            return self._stream is not None and self._session_id is not None

    def latest_jpeg(self) -> tuple[int, bytes | None]:
        with self._lock:
            stream = self._stream
        if stream is None:
            return -1, None
        return stream.latest_jpeg()

    def shutdown(self) -> None:
        """Stop everything (app shutdown); stamp the session as stopped."""
        with self._lock:
            session_id = self._session_id
            thread = self._thread
            stream = self._stream
            ptz = self._ptz
            factory = self._session_factory
            self._stop_event.set()
        if stream is not None:
            stream.stop()
        if thread is not None:
            thread.join(timeout=5.0)
        if ptz is not None:
            with contextlib.suppress(Exception):
                ptz.stop()
            ptz.close()
        if session_id is not None and factory is not None:
            with contextlib.suppress(Exception), factory() as db:
                row = db.get(CameraSession, session_id)
                if row is not None and row.status == "active":
                    row.status = "stopped"
                    row.ended_at = datetime.now(UTC)
                    db.commit()
        with self._lock:
            self._session_id = None
            self._stream = None
            self._ptz = None
            self._thread = None
            self._session_factory = None
            self._storage = None
            self._category = None
            self._unknown_current = 0
            self._unknown_sightings = 0

    def _wait_for_frames(self, stream: CameraStream) -> bool:
        deadline = time.monotonic() + self._connect_timeout
        while time.monotonic() < deadline:
            if stream.connected and stream.frame_id > 0:
                return True
            time.sleep(0.05)
        return stream.connected and stream.frame_id > 0

    def _run(self) -> None:
        session_id = self._session_id
        if session_id is None:
            return
        interval = max(0.05, settings.camera_detect_interval_seconds)
        while not self._stop_event.is_set():
            started = time.monotonic()
            self._sample(session_id)
            elapsed = time.monotonic() - started
            self._stop_event.wait(max(0.0, interval - elapsed))
        logger.info("camera session %s stopped", session_id)

    def _sample(self, session_id: int) -> None:
        stream = self._stream
        engine = self._engine
        gallery = self._gallery
        factory = self._session_factory
        if stream is None or engine is None or gallery is None:
            return
        if factory is None:
            return
        _, frame = stream.latest_frame()
        if frame is None:
            with self._lock:
                self._unknown_current = 0
            return
        storage = self._storage
        if storage is None:
            return
        db = factory()
        unknown_current = 0
        new_files: list[str] = []
        stale_files: list[str] = []
        try:
            image = Image.fromarray(frame)
            faces = engine.detect_and_embed(image)[: settings.max_faces]
            if not gallery.is_loaded:
                gallery.build_from_session(db, engine.model_name)
            matches = gallery.match(
                [face.embedding for face in faces],
                self._threshold,
                self._category,
            )
            now = datetime.now(UTC)
            for face, match in zip(faces, matches):
                if match.person_id is None:
                    unknown_current += 1
                    continue
                person = db.get(Person, match.person_id)
                if person is None:
                    unknown_current += 1
                    continue
                _upsert(
                    db,
                    session_id,
                    person,
                    match.similarity,
                    now,
                    image.crop(_crop_box(face)),
                    image,
                    storage,
                    new_files,
                    stale_files,
                )
            db.commit()
        except Exception:
            db.rollback()
            storage.delete_many(new_files)
            logger.exception(
                "camera session %s sample failed", session_id
            )
            return
        finally:
            db.close()
        storage.delete_many(stale_files)
        with self._lock:
            self._unknown_current = unknown_current
            self._unknown_sightings += unknown_current


def _upsert(
    db: Session,
    session_id: int,
    person: Person,
    similarity: float | None,
    now: datetime,
    crop: Image.Image,
    frame: Image.Image,
    storage: StorageService,
    new_files: list[str],
    stale_files: list[str],
) -> None:
    row = db.scalar(
        select(SessionPerson).where(
            SessionPerson.session_id == session_id,
            SessionPerson.person_id == person.id,
        )
    )
    if row is None:
        crop_path = storage.save_session_crop(crop, session_id)
        new_files.append(crop_path)
        frame_path = storage.save_session_frame(frame, session_id)
        new_files.append(frame_path)
        db.add(
            SessionPerson(
                session_id=session_id,
                person_id=person.id,
                name=person.name,
                first_seen=now,
                last_seen=now,
                sightings=1,
                best_similarity=similarity,
                crop_path=crop_path,
                frame_path=frame_path,
            )
        )
        return
    row.last_seen = now
    row.sightings += 1
    better = similarity is not None and (
        row.best_similarity is None or similarity > row.best_similarity
    )
    if better or row.crop_path is None or row.frame_path is None:
        crop_path = storage.save_session_crop(crop, session_id)
        new_files.append(crop_path)
        frame_path = storage.save_session_frame(frame, session_id)
        new_files.append(frame_path)
        if row.crop_path:
            stale_files.append(row.crop_path)
        if row.frame_path:
            stale_files.append(row.frame_path)
        row.crop_path = crop_path
        row.frame_path = frame_path
    if better:
        row.best_similarity = similarity


def _crop_box(face) -> tuple[int, int, int, int]:
    x, y, width, height = face.bbox
    return (x, y, x + width, y + height)


def display_name(session: CameraSession) -> str:
    return session.name or f"Session #{session.id}"


def export_csv(db: Session, session_id: int) -> tuple[str, str]:
    """Return (filename, CSV text with a BOM) for one session."""
    session = db.get(CameraSession, session_id)
    if session is None:
        raise NotFoundError("ບໍ່ພົບ session ກ້ອງ.")
    rows = sorted(
        session.people, key=lambda row: (row.first_seen, row.id)
    )
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "session_name",
            "started_at",
            "ended_at",
            "person",
            "first_seen",
            "last_seen",
            "sightings",
            "best_similarity",
        ]
    )
    name = display_name(session)
    for row in rows:
        writer.writerow(
            [
                name,
                _iso(session.started_at),
                _iso(session.ended_at),
                row.name or "Unknown",
                _iso(row.first_seen),
                _iso(row.last_seen),
                row.sightings,
                (
                    ""
                    if row.best_similarity is None
                    else f"{row.best_similarity:.4f}"
                ),
            ]
        )
    return f"session-{session.id}.csv", "﻿" + output.getvalue()


def _iso(value: datetime | None) -> str:
    return "" if value is None else value.isoformat(timespec="seconds")


def _match_threshold(db: Session) -> float:
    row = db.get(Setting, "match_threshold")
    return float(row.value) if row is not None else DEFAULT_MATCH_THRESHOLD


def close_stale_sessions(
    session_factory: Callable[[], Session] | None = None,
) -> int:
    """Mark sessions left `active` by a previous process as stopped."""
    factory = session_factory or SessionLocal
    now = datetime.now(UTC)
    with factory() as db:
        rows = db.scalars(
            select(CameraSession).where(
                CameraSession.status == "active"
            )
        ).all()
        for row in rows:
            row.status = "stopped"
            row.ended_at = now
        db.commit()
        return len(rows)
