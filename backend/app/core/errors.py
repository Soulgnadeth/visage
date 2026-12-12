"""Domain errors and global exception handlers (T-012).

Every error response uses one JSON shape (architecture §2.3):

    {"error": {"code": "NOT_FOUND", "message": "...", "details": ...}}

`details` is included only when provided. Status codes and codes follow
architecture §4.1.
"""

import logging

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("visage.errors")


class ApiError(Exception):
    """Base domain error rendered by `api_error_handler`."""

    status_code = 500
    code = "INTERNAL_ERROR"
    default_message = "ເກີດຂໍ້ຜິດພາດພາຍໃນເຊີບເວີ."

    def __init__(self, message: str | None = None, details=None):
        self.message = message or self.default_message
        self.details = details
        super().__init__(self.message)


class BadRequestError(ApiError):
    status_code = 400
    code = "BAD_REQUEST"
    default_message = "ຄຳຮ້ອງຂໍບໍ່ຖືກຕ້ອງ."


class NotFoundError(ApiError):
    status_code = 404
    code = "NOT_FOUND"
    default_message = "ບໍ່ພົບຂໍ້ມູນ."


class DuplicateNameError(ApiError):
    status_code = 409
    code = "DUPLICATE_NAME"
    default_message = "ມີບຸກຄົນຊື່ນີ້ແລ້ວ."


class FileTooLargeError(ApiError):
    status_code = 413
    code = "FILE_TOO_LARGE"
    default_message = "ໄຟລ໌ໃຫຍ່ເກີນຂີດຈຳກັດ."


class UnsupportedMediaError(ApiError):
    status_code = 415
    code = "UNSUPPORTED_MEDIA"
    default_message = "ຮອງຮັບສະເພາະຮູບ JPEG ແລະ PNG."


class InvalidInputError(ApiError):
    status_code = 422
    code = "VALIDATION_ERROR"
    default_message = "ຂໍ້ມູນບໍ່ຖືກຕ້ອງ."


class NoFaceError(ApiError):
    status_code = 422
    code = "NO_FACE"
    default_message = "ບໍ່ພົບໜ້າໃນຮູບ."


class MultipleFacesError(ApiError):
    status_code = 422
    code = "MULTIPLE_FACES"
    default_message = "ຮູບຕ້ອງມີໜ້າໜຶ່ງໜ້າເທົ່ານັ້ນ."


class ImageTooLargePixelsError(ApiError):
    status_code = 422
    code = "IMAGE_TOO_LARGE_PIXELS"
    default_message = "ຂະໜາດຮູບເກີນຂີດຈຳກັດພິກເຊລ."


class VideoTooLongError(ApiError):
    status_code = 422
    code = "VIDEO_TOO_LONG"
    default_message = "ວິດີໂອຍາວເກີນຂີດຈຳກັດ."


class ModelNotReadyError(ApiError):
    status_code = 503
    code = "MODEL_NOT_READY"
    default_message = "ໂມເດລໜ້າຍັງບໍ່ພ້ອມ."


class CameraUnavailableError(ApiError):
    status_code = 503
    code = "CAMERA_UNAVAILABLE"
    default_message = "ບໍ່ສາມາດເຊື່ອມຕໍ່ກັບກ້ອງໄດ້."


class SessionActiveError(ApiError):
    status_code = 409
    code = "SESSION_ACTIVE"
    default_message = "ມີ session ກ້ອງກຳລັງເຮັດວຽກຢູ່ແລ້ວ."


class DuplicateCategoryError(ApiError):
    status_code = 409
    code = "DUPLICATE_CATEGORY"
    default_message = "ມີໝວດຊື່ນີ້ແລ້ວ."


class CategoryInUseError(ApiError):
    status_code = 409
    code = "CATEGORY_IN_USE"
    default_message = "ໝວດນີ້ຍັງມີຄົນໃຊ້ຢູ່."


# Starlette status -> code for HTTPException raised by the framework itself
# (e.g. unknown route, wrong method). Documented codes win; others fall back.
_STATUS_CODES = {
    400: "BAD_REQUEST",
    404: "NOT_FOUND",
    409: "DUPLICATE_NAME",
    413: "FILE_TOO_LARGE",
    415: "UNSUPPORTED_MEDIA",
    422: "VALIDATION_ERROR",
    503: "MODEL_NOT_READY",
}


def error_payload(code: str, message: str, details=None) -> dict:
    """Build the common error body."""
    error = {"code": code, "message": message}
    if details is not None:
        error["details"] = details
    return {"error": error}


def api_error_handler(request: Request, exc: ApiError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content=error_payload(exc.code, exc.message, exc.details),
    )


def validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content=error_payload(
            "VALIDATION_ERROR", "ຂໍ້ມູນບໍ່ຖືກຕ້ອງ.", jsonable_encoder(exc.errors())
        ),
    )


def http_error_handler(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    fallback = "INTERNAL_ERROR" if exc.status_code >= 500 else "HTTP_ERROR"
    return JSONResponse(
        status_code=exc.status_code,
        content=error_payload(
            _STATUS_CODES.get(exc.status_code, fallback), str(exc.detail)
        ),
        headers=getattr(exc, "headers", None),
    )


def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error(
        "Unhandled error on %s %s", request.method, request.url.path, exc_info=exc
    )
    return JSONResponse(
        status_code=500,
        content=error_payload("INTERNAL_ERROR", "ເກີດຂໍ້ຜິດພາດພາຍໃນເຊີບເວີ."),
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Install all handlers on the app (call once in the app factory)."""
    app.add_exception_handler(ApiError, api_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(StarletteHTTPException, http_error_handler)
    app.add_exception_handler(Exception, unhandled_error_handler)
