"""Aggregates the v1 routers; mounted under `/api/v1` in `main.py`."""

from fastapi import APIRouter

from app.api.v1 import (
    analyses,
    camera,
    categories,
    health,
    persons,
    settings,
    videos,
)

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(persons.router)
api_router.include_router(categories.router)
api_router.include_router(analyses.router)
api_router.include_router(videos.router)
api_router.include_router(camera.router)
api_router.include_router(settings.router)
