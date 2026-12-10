"""Tests for `app.core.logging` (T-011, NFR-012)."""

import logging

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.logging import RequestLoggingMiddleware


def make_client() -> TestClient:
    app = FastAPI()
    app.add_middleware(RequestLoggingMiddleware)

    @app.get("/ping")
    def ping():
        return {"pong": True}

    @app.get("/boom")
    def boom():
        raise RuntimeError("boom")

    return TestClient(app, raise_server_exceptions=False)


def test_logs_method_path_status_and_duration(caplog):
    caplog.set_level(logging.INFO, logger="visage.request")

    response = make_client().get("/ping")

    assert response.status_code == 200
    messages = [record.getMessage() for record in caplog.records]
    assert any(
        message.startswith("GET /ping -> 200 ") and message.endswith(" ms")
        for message in messages
    ), messages


def test_logs_failed_requests_with_500(caplog):
    caplog.set_level(logging.INFO, logger="visage.request")

    response = make_client().get("/boom")

    assert response.status_code == 500
    messages = [record.getMessage() for record in caplog.records]
    assert any(
        message.startswith("GET /boom -> 500 ") and message.endswith(" ms")
        for message in messages
    ), messages
