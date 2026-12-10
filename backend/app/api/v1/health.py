"""Health endpoint (T-018; E-16)."""

from fastapi import APIRouter, Request

from app.core.config import settings

router = APIRouter()


@router.get("/health")
def health(request: Request) -> dict:
    """Service status and model readiness (E-16)."""
    engine = getattr(request.app.state, "face_engine", None)
    return {
        "status": "ok",
        "model_ready": engine is not None,
        "model_name": (
            engine.model_name if engine is not None else settings.model_name
        ),
    }
