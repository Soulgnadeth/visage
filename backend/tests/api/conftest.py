"""Shared API test fixtures: apps over temporary databases."""

import uuid
from contextlib import contextmanager
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.db.session import get_db, make_engine
from app.main import create_app
from app.services.category_service import seed_default_categories
from tests.fake_engine import FakeFaceEngine


@contextmanager
def _api_context(tmp_path, engine_factory, camera_manager=None):
    engine = make_engine(tmp_path / f"api-{uuid.uuid4().hex}.db")
    Base.metadata.create_all(engine)
    seed_default_categories(engine)
    session_factory = sessionmaker(
        bind=engine, autoflush=False, expire_on_commit=False
    )
    app = create_app(
        engine_factory=engine_factory,
        storage_dir=tmp_path / "storage",
        camera_manager=camera_manager,
    )

    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app, raise_server_exceptions=False) as client:
        yield SimpleNamespace(
            client=client, session_factory=session_factory, app=app
        )
    engine.dispose()


@pytest.fixture
def api_factory(tmp_path):
    def build(engine_factory, camera_manager=None):
        return _api_context(tmp_path, engine_factory, camera_manager)

    return build


@pytest.fixture
def api(api_factory):
    with api_factory(FakeFaceEngine) as context:
        yield context


@pytest.fixture
def client(api):
    return api.client
