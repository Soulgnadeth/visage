"""Camera RTSP stream and ONVIF PTZ client (T-076; FR-022, FR-025).

`CameraStream` owns one RTSP connection and publishes the latest frame as
RGB (for recognition) and as JPEG (for the MJPEG endpoint). It reconnects
with backoff when the camera drops. `OnvifPtzClient` sends
`ContinuousMove` / `Stop` with WS-Security UsernameToken; the Reolink E1 Pro
is velocity-only (no home or position feedback), so callers must always send
`Stop` when a button is released.

Both reuse `opencv-python-headless` and `httpx`; no new dependency is added.
RTSP credentials are percent-encoded because camera passwords may contain
reserved characters (e.g. `@`).
"""

import base64
import contextlib
import hashlib
import os
import re
import sys
import threading
import urllib.parse
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import cv2
import httpx
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from app.core.errors import CameraUnavailableError

DEFAULT_RTSP_PATH = "/h264Preview_01_sub"
DEFAULT_JPEG_WIDTH = 640
DEFAULT_JPEG_QUALITY = 80
DEFAULT_PTZ_SPEED = 0.6

_DIRECTIONS: dict[str, tuple[float, float]] = {
    "left": (-1.0, 0.0),
    "right": (1.0, 0.0),
    "up": (0.0, 1.0),
    "down": (0.0, -1.0),
}

_DEVICE_SERVICE = "/onvif/device_service"
_MEDIA_SERVICE = "/onvif/media_service"
_PTZ_SERVICE = "/onvif/ptz_service"

_GET_SERVICES = (
    '<tds:GetServices xmlns:tds="http://www.onvif.org/ver10/device/wsdl">'
    "<tds:IncludeCapability>false</tds:IncludeCapability>"
    "</tds:GetServices>"
)
_GET_PROFILES = (
    '<trt:GetProfiles xmlns:trt="http://www.onvif.org/ver10/media/wsdl"/>'
)
_SECURITY_TEMPLATE = (
    "<s:Header>"
    '<wsse:Security xmlns:wsse="http://docs.oasis-open.org/wss/2004/01/'
    'oasis-200401-wss-wssecurity-secext-1.0.xsd" '
    'xmlns:wsu="http://docs.oasis-open.org/wss/2004/01/'
    'oasis-200401-wss-wssecurity-utility-1.0.xsd">'
    "<wsse:UsernameToken>"
    "<wsse:Username>{user}</wsse:Username>"
    '<wsse:Password Type="http://docs.oasis-open.org/wss/2004/01/'
    'oasis-200401-wss-username-token-profile-1.0#PasswordDigest">'
    "{digest}</wsse:Password>"
    '<wsse:Nonce EncodingType="http://docs.oasis-open.org/wss/2004/01/'
    'oasis-200401-wss-soap-message-security-1.0#Base64Binary">'
    "{nonce}</wsse:Nonce>"
    "<wsu:Created>{created}</wsu:Created>"
    "</wsse:UsernameToken></wsse:Security></s:Header>"
)


def build_rtsp_url(
    ip: str,
    port: int = 554,
    user: str = "",
    password: str = "",
    path: str = DEFAULT_RTSP_PATH,
) -> str:
    """Build an RTSP URL with the credentials percent-encoded."""
    if not ip:
        raise CameraUnavailableError("ຍັງບໍ່ໄດ້ຕັ້ງຄ່າ IP ຂອງກ້ອງ.")
    path = path or DEFAULT_RTSP_PATH
    if not path.startswith("/"):
        path = "/" + path
    credentials = ""
    if user:
        credentials = (
            f"{urllib.parse.quote(user, safe='')}:"
            f"{urllib.parse.quote(password, safe='')}@"
        )
    return f"rtsp://{credentials}{ip}:{port}{path}"


@dataclass(frozen=True)
class OverlayBox:
    """One face box and label drawn on MJPEG frames (AD-29)."""

    x: int
    y: int
    w: int
    h: int
    label: str
    known: bool = True


_FONT_CANDIDATES = (
    Path(__file__).resolve().parents[3]
    / "frontend"
    / "public"
    / "fonts"
    / "noto-serif-lao"
    / "NotoSerifLao-Regular.ttf",
    Path(os.environ.get("WINDIR", "C:/Windows"))
    / "Fonts"
    / "PhetsarathOT-Regular.ttf",
    Path(os.environ.get("WINDIR", "C:/Windows"))
    / "Fonts"
    / "NotoSerifLao-Regular.ttf",
    Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / "LaoUI.ttf",
    Path("/usr/share/fonts/truetype/noto/NotoSerifLao-Regular.ttf"),
    Path("/usr/share/fonts/truetype/phetsarath/PhetsarathOT-Regular.ttf"),
)
_FONT_CACHE: dict[int, ImageFont.FreeTypeFont | None] = {}


def _load_lao_font(size: int) -> ImageFont.FreeTypeFont | None:
    """Load a Lao-capable TrueType font for overlay labels (A-19)."""
    if size in _FONT_CACHE:
        return _FONT_CACHE[size]
    loaded: ImageFont.FreeTypeFont | None = None
    for candidate in _FONT_CANDIDATES:
        if not candidate.is_file():
            continue
        try:
            loaded = ImageFont.truetype(str(candidate), size=size)
            break
        except OSError:
            continue
    _FONT_CACHE[size] = loaded
    return loaded


def _fallback_text(box: OverlayBox) -> str:
    if box.label.isascii():
        return box.label
    return "Person" if box.known else "Unknown"


def draw_overlays(
    frame_bgr: np.ndarray, overlays: list[OverlayBox]
) -> np.ndarray:
    """Return a BGR copy with face boxes and labels drawn (AD-29)."""
    height, width = frame_bgr.shape[:2]
    font_size = max(12, min(20, width // 40))
    font = _load_lao_font(font_size)
    if font is None:
        out = frame_bgr.copy()
        for box in overlays:
            color = (94, 197, 34) if box.known else (68, 68, 239)
            x1, y1, x2, y2 = _box_rect(box, width, height)
            cv2.rectangle(out, (x1, y1), (x2, y2), color, 2)
            cv2.putText(
                out,
                _fallback_text(box),
                (x1, max(12, y1 - 4)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                color,
                1,
                cv2.LINE_AA,
            )
        return out

    image = Image.fromarray(cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(image)
    stroke = max(2, width // 320)
    for box in overlays:
        color = (34, 197, 94) if box.known else (239, 68, 68)
        x1, y1, x2, y2 = _box_rect(box, width, height)
        draw.rectangle([x1, y1, x2, y2], outline=color, width=stroke)
        label = box.label
        bounds = draw.textbbox((0, 0), label, font=font)
        text_width = bounds[2] - bounds[0]
        text_height = bounds[3] - bounds[1]
        label_y = y1 - text_height - 8
        if label_y < 0:
            label_y = y1 + 2
        label_x = max(0, min(x1, width - text_width - 10))
        draw.rectangle(
            [
                label_x,
                label_y,
                label_x + text_width + 8,
                label_y + text_height + 6,
            ],
            fill=color,
        )
        draw.text(
            (label_x + 4, label_y + 2 - bounds[1]),
            label,
            font=font,
            fill=(255, 255, 255),
        )
    return cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2BGR)


def _box_rect(
    box: OverlayBox, width: int, height: int
) -> tuple[int, int, int, int]:
    x1 = max(0, min(int(box.x), width - 1))
    y1 = max(0, min(int(box.y), height - 1))
    x2 = max(x1 + 1, min(int(box.x + box.w), width))
    y2 = max(y1 + 1, min(int(box.y + box.h), height))
    return x1, y1, x2, y2


def encode_jpeg(
    frame_bgr: np.ndarray,
    width: int = DEFAULT_JPEG_WIDTH,
    quality: int = DEFAULT_JPEG_QUALITY,
) -> bytes:
    """Downscale to `width` (if wider) and encode one JPEG frame."""
    frame = frame_bgr
    if width > 0:
        height, current_width = frame.shape[:2]
        if current_width > width:
            scale = width / current_width
            frame = cv2.resize(
                frame,
                (width, max(1, round(height * scale))),
                interpolation=cv2.INTER_AREA,
            )
    ok, buffer = cv2.imencode(
        ".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, int(quality)]
    )
    if not ok:
        raise CameraUnavailableError("ບໍ່ສາມາດສ້າງຮູບ JPEG ຈາກ frame ໄດ້.")
    return buffer.tobytes()


class CameraStream:
    """One background reader (RTSP or webcam) with RGB/JPEG snapshots."""

    def __init__(
        self,
        url: str | int,
        *,
        jpeg_width: int = DEFAULT_JPEG_WIDTH,
        jpeg_quality: int = DEFAULT_JPEG_QUALITY,
        capture_factory: Callable[[str | int], Any] | None = None,
        reconnect_delay: float = 2.0,
        max_reconnect_delay: float = 10.0,
    ) -> None:
        self._url = url
        self._jpeg_width = jpeg_width
        self._jpeg_quality = jpeg_quality
        self._capture_factory = capture_factory or _open_capture
        self._reconnect_delay = reconnect_delay
        self._max_reconnect_delay = max_reconnect_delay
        self._stop_event = threading.Event()
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None
        self._capture: Any | None = None
        self._frame_id = 0
        self._frame: np.ndarray | None = None
        self._jpeg: bytes | None = None
        self._connected = False
        self._last_error: str | None = None
        self._overlays: list[OverlayBox] = []
        self._overlay_size: tuple[int, int] | None = None

    @property
    def connected(self) -> bool:
        with self._lock:
            return self._connected

    @property
    def last_error(self) -> str | None:
        with self._lock:
            return self._last_error

    @property
    def frame_id(self) -> int:
        with self._lock:
            return self._frame_id

    def latest_frame(self) -> tuple[int, np.ndarray | None]:
        """Return (frame id, latest RGB frame) for recognition."""
        with self._lock:
            return self._frame_id, self._frame

    def latest_jpeg(self) -> tuple[int, bytes | None]:
        """Return (frame id, latest JPEG bytes) for the MJPEG endpoint."""
        with self._lock:
            return self._frame_id, self._jpeg

    def set_overlays(
        self, overlays: list[OverlayBox], frame_size: tuple[int, int]
    ) -> None:
        """Set boxes in (x, y, w, h) pixels for frames of this size."""
        with self._lock:
            self._overlays = list(overlays)
            self._overlay_size = frame_size

    def clear_overlays(self) -> None:
        with self._lock:
            self._overlays = []
            self._overlay_size = None

    def start(self) -> None:
        with self._lock:
            if self._thread is not None and self._thread.is_alive():
                return
            self._stop_event.clear()
            self._thread = threading.Thread(
                target=self._run, name="camera-stream", daemon=True
            )
            thread = self._thread
        thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        with self._lock:
            thread = self._thread
        if thread is not None:
            thread.join(timeout=2.0)
            if thread.is_alive():
                with self._lock:
                    capture = self._capture
                if capture is not None:
                    with contextlib.suppress(Exception):
                        capture.release()
                thread.join(timeout=3.0)
        with self._lock:
            self._connected = False
            self._capture = None
            self._thread = None
            self._overlays = []
            self._overlay_size = None

    def _run(self) -> None:
        delay = self._reconnect_delay
        while not self._stop_event.is_set():
            capture = None
            try:
                capture = self._capture_factory(self._url)
                if capture is None or not capture.isOpened():
                    message = (
                        "ບໍ່ສາມາດເປີດ webcam ໄດ້."
                        if isinstance(self._url, int)
                        else "ບໍ່ສາມາດເປີດ RTSP ໄດ້."
                    )
                    self._mark_disconnected(message)
                else:
                    with self._lock:
                        self._capture = capture
                        self._connected = True
                        self._last_error = None
                    delay = self._reconnect_delay
                    while not self._stop_event.is_set():
                        ok, frame = capture.read()
                        if not ok or frame is None:
                            self._mark_disconnected("ສັນຍານວິດີໂອຂາດ.")
                            break
                        self._publish(frame)
            except (cv2.error, OSError, RuntimeError) as exc:
                self._mark_disconnected(str(exc))
            finally:
                if capture is not None:
                    with contextlib.suppress(Exception):
                        capture.release()
                with self._lock:
                    if self._capture is capture:
                        self._capture = None
                    self._connected = False
            if not self._stop_event.is_set():
                self._stop_event.wait(delay)
                delay = min(delay * 2, self._max_reconnect_delay)

    def _publish(self, frame_bgr: np.ndarray) -> None:
        height, width = frame_bgr.shape[:2]
        with self._lock:
            overlays = list(self._overlays)
            overlay_size = self._overlay_size
        jpeg_frame = frame_bgr
        if overlays and overlay_size == (width, height):
            jpeg_frame = draw_overlays(frame_bgr, overlays)
        try:
            jpeg = encode_jpeg(
                jpeg_frame, self._jpeg_width, self._jpeg_quality
            )
        except CameraUnavailableError:
            jpeg = None
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        with self._lock:
            self._frame_id += 1
            self._frame = rgb
            if jpeg is not None:
                self._jpeg = jpeg

    def _mark_disconnected(self, message: str) -> None:
        with self._lock:
            self._connected = False
            self._last_error = message
            self._overlays = []
            self._overlay_size = None


class OnvifPtzClient:
    """ONVIF `ContinuousMove` / `Stop` for the Reolink E1 Pro (AD-17)."""

    def __init__(
        self,
        host: str,
        port: int = 8000,
        user: str = "",
        password: str = "",
        *,
        client: httpx.Client | None = None,
        timeout: float = 5.0,
        media_service: str | None = None,
        ptz_service: str | None = None,
        profile_token: str | None = None,
    ) -> None:
        if not host:
            raise CameraUnavailableError("ຍັງບໍ່ໄດ້ຕັ້ງຄ່າ IP ຂອງກ້ອງ.")
        self._base_url = f"http://{host}:{port}"
        self._user = user
        self._password = password
        self._client = client or httpx.Client(timeout=timeout)
        self._owns_client = client is None
        self._media_service = media_service
        self._ptz_service = ptz_service
        self._profile_token = profile_token

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def move(
        self, direction: str, speed: float = DEFAULT_PTZ_SPEED
    ) -> None:
        """Start a continuous pan/tilt move in `direction`."""
        if direction not in _DIRECTIONS:
            raise ValueError(f"unknown PTZ direction: {direction}")
        speed = min(1.0, max(0.0, float(speed)))
        if speed == 0.0:
            self.stop()
            return
        x, y = _DIRECTIONS[direction]
        profile = self._ensure_profile()
        body = (
            '<tptz:ContinuousMove '
            'xmlns:tptz="http://www.onvif.org/ver20/ptz/wsdl">'
            f"<tptz:ProfileToken>{profile}</tptz:ProfileToken>"
            "<tptz:Velocity>"
            '<tt:PanTilt xmlns:tt="http://www.onvif.org/ver10/schema" '
            f'x="{x * speed:g}" y="{y * speed:g}"/>'
            "</tptz:Velocity></tptz:ContinuousMove>"
        )
        self._soap(self._ptz_service, body)

    def stop(self) -> None:
        """Stop all pan/tilt movement."""
        profile = self._ensure_profile()
        body = (
            '<tptz:Stop xmlns:tptz="http://www.onvif.org/ver20/ptz/wsdl">'
            f"<tptz:ProfileToken>{profile}</tptz:ProfileToken>"
            "<tptz:PanTilt>true</tptz:PanTilt>"
            "<tptz:Zoom>false</tptz:Zoom></tptz:Stop>"
        )
        self._soap(self._ptz_service, body)

    def ptz(
        self,
        direction: str = "left",
        action: str = "start",
        speed: float = DEFAULT_PTZ_SPEED,
    ) -> None:
        """Handle one hold/release event for the UI buttons."""
        if action == "stop":
            self.stop()
        elif action == "start":
            self.move(direction, speed)
        else:
            raise ValueError(f"unknown PTZ action: {action}")

    def _ensure_profile(self) -> str:
        self._ensure_services()
        if self._profile_token:
            return self._profile_token
        text = self._soap(self._media_service, _GET_PROFILES)
        tokens = re.findall(
            r'<trt:Profiles[^>]*token="([^"]+)"', text
        )
        if not tokens:
            raise CameraUnavailableError("ບໍ່ພົບ ONVIF profile ຂອງກ້ອງ.")
        self._profile_token = tokens[0]
        return self._profile_token

    def _ensure_services(self) -> None:
        if self._media_service and self._ptz_service:
            return
        text = self._soap(
            self._base_url + _DEVICE_SERVICE, _GET_SERVICES
        )
        for block in re.findall(
            r"<tds:Service>(.*?)</tds:Service>", text, re.DOTALL
        ):
            namespace = re.search(
                r"<tds:Namespace>([^<]+)</tds:Namespace>", block
            )
            address = re.search(
                r"<tds:XAddr>([^<]+)</tds:XAddr>", block
            )
            if namespace is None or address is None:
                continue
            if "ver10/media/wsdl" in namespace.group(1):
                self._media_service = address.group(1)
            elif "ver20/ptz/wsdl" in namespace.group(1):
                self._ptz_service = address.group(1)
        if not self._media_service:
            self._media_service = self._base_url + _MEDIA_SERVICE
        if not self._ptz_service:
            self._ptz_service = self._base_url + _PTZ_SERVICE

    def _soap(self, url: str, body: str) -> str:
        nonce = os.urandom(16)
        created = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        digest = base64.b64encode(
            hashlib.sha1(
                nonce + created.encode() + self._password.encode()
            ).digest()
        ).decode()
        security = _SECURITY_TEMPLATE.format(
            user=self._user,
            digest=digest,
            nonce=base64.b64encode(nonce).decode(),
            created=created,
        )
        envelope = (
            '<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope">'
            f"{security}<s:Body>{body}</s:Body></s:Envelope>"
        )
        try:
            response = self._client.post(
                url,
                content=envelope,
                headers={
                    "Content-Type": "application/soap+xml; charset=utf-8"
                },
            )
        except httpx.HTTPError as exc:
            raise CameraUnavailableError(
                "ບໍ່ສາມາດເຊື່ອມຕໍ່ກັບ ONVIF ຂອງກ້ອງໄດ້."
            ) from exc
        if response.status_code != 200:
            raise CameraUnavailableError(
                f"ກ້ອງຕອບສະໜອງ ONVIF ດ້ວຍສະຖານະ {response.status_code}."
            )
        return response.text


def _open_webcam_capture(index: int) -> Any:
    """Open a local webcam; on Windows try DirectShow first (AD-27)."""
    backends = (
        [cv2.CAP_DSHOW, cv2.CAP_ANY]
        if sys.platform == "win32"
        else [cv2.CAP_ANY]
    )
    for backend in backends:
        try:
            capture = cv2.VideoCapture(index, backend)
        except cv2.error:
            continue
        if capture.isOpened():
            return capture
        with contextlib.suppress(Exception):
            capture.release()
    return cv2.VideoCapture(index)


def _open_capture(source: str | int) -> Any:
    if isinstance(source, int):
        return _open_webcam_capture(source)
    return cv2.VideoCapture(source, cv2.CAP_FFMPEG)
