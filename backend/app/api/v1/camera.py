"""Camera session API (T-077, T-081; FR-022 ... FR-029)."""

import asyncio
from typing import Annotated

from fastapi import APIRouter, File, Query, Response, UploadFile, status
from fastapi.responses import StreamingResponse

from app.api.deps import (
    CameraManagerDep,
    DbSession,
    FaceEngineDep,
    GalleryIndexDep,
    StorageDep,
)
from app.core.errors import NotFoundError, SessionActiveError
from app.models import CameraSession
from app.schemas.camera import (
    CameraConfigIn,
    CameraConfigOut,
    CameraFrameBox,
    CameraFrameOut,
    CameraPersonOut,
    CameraSessionOut,
    CameraSessionSummary,
    PtzIn,
    SessionCreateIn,
)
from app.schemas.common import Page
from app.services import camera_config_service
from app.services.analysis_service import decode_upload
from app.services.camera_session_service import (
    CameraSessionManager,
    display_name,
)
from app.services.camera_session_service import (
    export_csv as build_csv,
)
from app.services.storage_service import StorageService

router = APIRouter(prefix="/camera", tags=["camera"])

BOUNDARY = "frame"
_MJPEG_TYPE = f"multipart/x-mixed-replace; boundary={BOUNDARY}"


def _to_out(
    session: CameraSession,
    manager: CameraSessionManager,
    storage: StorageService,
) -> CameraSessionOut:
    connected, unknown_current, unknown_sightings = manager.info(
        session.id, session.status
    )
    rows = sorted(session.people, key=lambda row: (row.first_seen, row.id))
    return CameraSessionOut(
        id=session.id,
        name=display_name(session),
        source=session.source or "reolink",
        category_used=session.category_used,
        status=session.status,
        started_at=session.started_at,
        ended_at=session.ended_at,
        connected=connected,
        people=[
            CameraPersonOut(
                person_id=row.person_id,
                name=row.name,
                first_seen=row.first_seen,
                last_seen=row.last_seen,
                sightings=row.sightings,
                best_similarity=row.best_similarity,
                crop_url=(
                    storage.url_for(row.crop_path)
                    if row.crop_path
                    else None
                ),
                frame_url=(
                    storage.url_for(row.frame_path)
                    if row.frame_path
                    else None
                ),
            )
            for row in rows
        ],
        unknown_current=unknown_current,
        unknown_sightings=unknown_sightings,
    )


@router.get("/config")
def get_camera_config(db: DbSession) -> CameraConfigOut:
    return CameraConfigOut(**camera_config_service.public_config(db))


@router.put("/config")
def update_camera_config(
    payload: CameraConfigIn,
    db: DbSession,
    manager: CameraManagerDep,
) -> CameraConfigOut:
    if manager.status(db) is not None:
        raise SessionActiveError()
    config = camera_config_service.update_config(
        db, payload.ip, payload.user, payload.password
    )
    return CameraConfigOut(
        ip=config.ip,
        user=config.user,
        password_set=bool(config.password),
    )


@router.post(
    "/sessions", status_code=status.HTTP_201_CREATED
)
def start_session(
    db: DbSession,
    engine: FaceEngineDep,
    gallery: GalleryIndexDep,
    storage: StorageDep,
    manager: CameraManagerDep,
    payload: SessionCreateIn | None = None,
) -> CameraSessionOut:
    session = manager.start(
        db,
        engine,
        gallery,
        storage,
        payload.name if payload else None,
        payload.category if payload else None,
        payload.source if payload else "reolink",
    )
    return _to_out(session, manager, storage)


@router.get("/sessions")
def list_sessions(
    db: DbSession,
    manager: CameraManagerDep,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    query: str | None = None,
) -> Page[CameraSessionSummary]:
    rows, total = manager.history(db, page, page_size, query=query)
    return Page(
        items=[
            CameraSessionSummary(
                id=session.id,
                name=display_name(session),
                source=session.source or "reolink",
                category_used=session.category_used,
                status=session.status,
                started_at=session.started_at,
                ended_at=session.ended_at,
                people_count=count,
            )
            for session, count in rows
        ],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("/sessions/{session_id}/frame")
def post_browser_frame(
    session_id: int,
    db: DbSession,
    manager: CameraManagerDep,
    frame: Annotated[UploadFile, File()],
) -> CameraFrameOut:
    image = decode_upload(frame.file.read())
    result = manager.process_browser_frame(db, session_id, image)
    return CameraFrameOut(
        width=result.width,
        height=result.height,
        boxes=[
            CameraFrameBox(
                x=box.x,
                y=box.y,
                w=box.w,
                h=box.h,
                label=box.label,
                known=box.known,
            )
            for box in result.boxes
        ],
    )


@router.post("/sessions/{session_id}/continue")
def continue_session(
    session_id: int,
    db: DbSession,
    engine: FaceEngineDep,
    gallery: GalleryIndexDep,
    storage: StorageDep,
    manager: CameraManagerDep,
) -> CameraSessionOut:
    return _to_out(
        manager.continue_session(
            db, engine, gallery, storage, session_id
        ),
        manager,
        storage,
    )


@router.post("/sessions/{session_id}/stop")
def stop_session(
    session_id: int,
    db: DbSession,
    storage: StorageDep,
    manager: CameraManagerDep,
) -> CameraSessionOut:
    return _to_out(manager.stop(db, session_id), manager, storage)


@router.delete(
    "/sessions/{session_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_session(
    session_id: int,
    db: DbSession,
    storage: StorageDep,
    manager: CameraManagerDep,
) -> None:
    manager.delete(db, storage, session_id)


@router.get("/status")
def camera_status(
    db: DbSession,
    storage: StorageDep,
    manager: CameraManagerDep,
) -> CameraSessionOut | None:
    session = manager.status(db)
    if session is None:
        return None
    return _to_out(session, manager, storage)


@router.get("/sessions/{session_id}/export.csv")
def export_session_csv(session_id: int, db: DbSession) -> Response:
    filename, content = build_csv(db, session_id)
    return Response(
        content=content,
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        },
    )


@router.get("/sessions/{session_id}")
def get_session(
    session_id: int,
    db: DbSession,
    storage: StorageDep,
    manager: CameraManagerDep,
) -> CameraSessionOut:
    session = db.get(CameraSession, session_id)
    if session is None:
        raise NotFoundError("ບໍ່ພົບ session ກ້ອງ.")
    return _to_out(session, manager, storage)


@router.get("/stream")
def camera_stream(manager: CameraManagerDep) -> StreamingResponse:
    if not manager.has_active_stream():
        raise NotFoundError("ບໍ່ມີ session ກ້ອງທີ່ກຳລັງເຮັດວຽກ.")
    return StreamingResponse(_mjpeg(manager), media_type=_MJPEG_TYPE)


async def _mjpeg(manager: CameraSessionManager):
    last_id = -1
    while manager.has_active_stream():
        frame_id, jpeg = manager.latest_jpeg()
        if jpeg is not None and frame_id != last_id:
            last_id = frame_id
            header = (
                f"--{BOUNDARY}\r\nContent-Type: image/jpeg\r\n"
                f"Content-Length: {len(jpeg)}\r\n\r\n"
            )
            yield header.encode() + jpeg + b"\r\n"
        await asyncio.sleep(0.05)


@router.post("/ptz", status_code=status.HTTP_204_NO_CONTENT)
def camera_ptz(payload: PtzIn, manager: CameraManagerDep) -> None:
    manager.ptz(payload.direction, payload.action, payload.speed)
