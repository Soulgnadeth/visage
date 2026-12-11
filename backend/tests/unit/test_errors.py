"""Tests for `app.core.errors` (T-012)."""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.errors import (
    ApiError,
    BadRequestError,
    DuplicateNameError,
    FileTooLargeError,
    ImageTooLargePixelsError,
    InvalidInputError,
    ModelNotReadyError,
    MultipleFacesError,
    NoFaceError,
    NotFoundError,
    UnsupportedMediaError,
    VideoTooLongError,
    register_exception_handlers,
)

API_ERRORS = [
    (BadRequestError, 400, "BAD_REQUEST"),
    (NotFoundError, 404, "NOT_FOUND"),
    (DuplicateNameError, 409, "DUPLICATE_NAME"),
    (FileTooLargeError, 413, "FILE_TOO_LARGE"),
    (UnsupportedMediaError, 415, "UNSUPPORTED_MEDIA"),
    (InvalidInputError, 422, "VALIDATION_ERROR"),
    (NoFaceError, 422, "NO_FACE"),
    (MultipleFacesError, 422, "MULTIPLE_FACES"),
    (ImageTooLargePixelsError, 422, "IMAGE_TOO_LARGE_PIXELS"),
    (VideoTooLongError, 422, "VIDEO_TOO_LONG"),
    (ModelNotReadyError, 503, "MODEL_NOT_READY"),
    (ApiError, 500, "INTERNAL_ERROR"),
]


def make_app(**routes) -> TestClient:
    app = FastAPI()
    register_exception_handlers(app)
    for path, endpoint in routes.items():
        app.get("/" + path)(endpoint)
    return TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize("error_cls,status_code,code", API_ERRORS)
def test_domain_errors_use_common_shape(error_cls, status_code, code):
    def fail():
        raise error_cls()

    response = make_app(fail=fail).get("/fail")

    assert response.status_code == status_code
    body = response.json()
    assert body["error"]["code"] == code
    assert body["error"]["message"] == error_cls.default_message
    assert "details" not in body["error"]


def test_custom_message_and_details_are_returned():
    def fail():
        raise BadRequestError("Name is required.", details={"field": "name"})

    body = make_app(fail=fail).get("/fail").json()

    assert body["error"]["message"] == "Name is required."
    assert body["error"]["details"] == {"field": "name"}


def test_request_validation_uses_common_shape():
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/items")
    def items(q: int):
        return {"q": q}

    response = TestClient(app).get("/items", params={"q": "not-a-number"})

    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "VALIDATION_ERROR"
    assert isinstance(body["error"]["details"], list)
    assert body["error"]["details"]


def test_unknown_route_uses_common_shape():
    response = make_app().get("/does-not-exist")

    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "NOT_FOUND"
    assert body["error"]["message"]


def test_unhandled_exception_returns_500_internal_error():
    def boom():
        raise RuntimeError("boom")

    response = make_app(boom=boom).get("/boom")

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "INTERNAL_ERROR"
