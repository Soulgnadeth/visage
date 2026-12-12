"""FastAPI app factory and lifespan (T-018).

Startup: configure logging, create/seed the DB, load the face engine once.
If the model fails to load the app still starts and `/health` reports
`model_ready: false` (E-16). Run with:

    cd backend && uvicorn app.main:app --reload --port 8000
"""

import contextlib
import logging
from collections.abc import Callable
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.core.config import settings
from app.core.errors import register_exception_handlers
from app.core.logging import RequestLoggingMiddleware, setup_logging
from app.db.init_db import init_db
from app.services.camera_session_service import (
    CameraSessionManager,
    close_stale_sessions,
)
from app.services.face_engine import FaceEngine, InsightFaceEngine
from app.services.gallery_index import GalleryIndex
from app.services.storage_service import StorageService

logger = logging.getLogger("visage.app")


def create_app(
    engine_factory: Callable[[], FaceEngine] | None = None,
    storage_dir: Path | None = None,
    camera_manager: CameraSessionManager | None = None,
) -> FastAPI:
    """Build the app; tests inject a fake engine and a temp storage folder."""
    setup_logging()
    factory = engine_factory or (
        lambda: InsightFaceEngine(settings.model_name)
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        init_db()
        app.state.gallery_index = GalleryIndex()
        app.state.camera = camera_manager or CameraSessionManager()
        close_stale_sessions()
        try:
            app.state.face_engine = factory()
            logger.info("Face engine ready: %s", app.state.face_engine.model_name)
        except Exception:
            logger.exception("Face engine failed to load")
            app.state.face_engine = None
        yield
        with contextlib.suppress(Exception):
            app.state.camera.shutdown()
        app.state.face_engine = None

    storage = StorageService(storage_dir)
    storage.root.mkdir(parents=True, exist_ok=True)

    app = FastAPI(title="Visage API", lifespan=lifespan)
    app.state.storage = storage
    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.cors_origin],
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["*"],
    )
    register_exception_handlers(app)
    app.include_router(api_router, prefix="/api/v1")
    app.mount("/media", StaticFiles(directory=storage.root), name="media")
    return app


app = create_app()
