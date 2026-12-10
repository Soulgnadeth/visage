"""Logging setup and per-request timing middleware (T-011, NFR-012).

`setup_logging()` configures one root stream handler; the app calls it once
at startup. `RequestLoggingMiddleware` logs every HTTP request with its
method, path, status code and duration in milliseconds.

Wire it in the app factory:

    setup_logging()
    app.add_middleware(RequestLoggingMiddleware)
"""

import logging
import time

logger = logging.getLogger("visage.request")


def setup_logging(level: int = logging.INFO) -> None:
    """Configure the root logger once (plain text for a local app)."""
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


class RequestLoggingMiddleware:
    """Pure ASGI middleware that logs method, path, status and ms."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        method = scope["method"]
        path = scope["path"]
        start = time.perf_counter()
        status_code = None

        async def send_wrapper(message):
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = message["status"]
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        except Exception:
            duration_ms = (time.perf_counter() - start) * 1000
            logger.exception("%s %s -> 500 %.1f ms", method, path, duration_ms)
            raise

        duration_ms = (time.perf_counter() - start) * 1000
        logger.info("%s %s -> %s %.1f ms", method, path, status_code, duration_ms)
