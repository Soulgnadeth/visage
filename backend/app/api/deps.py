"""Shared FastAPI dependencies (T-025)."""

from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.core.errors import ModelNotReadyError
from app.db.session import get_db
from app.services.camera_session_service import CameraSessionManager
from app.services.face_engine import FaceEngine
from app.services.gallery_index import GalleryIndex
from app.services.storage_service import StorageService

DbSession = Annotated[Session, Depends(get_db)]


def get_storage(request: Request) -> StorageService:
    return request.app.state.storage


def get_face_engine(request: Request) -> FaceEngine:
    """The model loaded at startup; 503 until it is ready (E-16)."""
    engine = getattr(request.app.state, "face_engine", None)
    if engine is None:
        raise ModelNotReadyError()
    return engine


def get_gallery_index(request: Request) -> GalleryIndex:
    return request.app.state.gallery_index


def get_camera_manager(request: Request) -> CameraSessionManager:
    return request.app.state.camera


FaceEngineDep = Annotated[FaceEngine, Depends(get_face_engine)]
GalleryIndexDep = Annotated[GalleryIndex, Depends(get_gallery_index)]
StorageDep = Annotated[StorageService, Depends(get_storage)]
CameraManagerDep = Annotated[
    CameraSessionManager, Depends(get_camera_manager)
]
