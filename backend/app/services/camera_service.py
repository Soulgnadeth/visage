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
import threading
import urllib.parse
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

import cv2
import httpx
import numpy as np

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
    """One background RTSP reader with RGB + JPEG snapshots and reconnect."""

    def __init__(
        self,
        url: str,
        *,
        jpeg_width: int = DEFAULT_JPEG_WIDTH,
        jpeg_quality: int = DEFAULT_JPEG_QUALITY,
        capture_factory: Callable[[str], Any] | None = None,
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

    def _run(self) -> None:
        delay = self._reconnect_delay
        while not self._stop_event.is_set():
            capture = None
            try:
                capture = self._capture_factory(self._url)
                if capture is None or not capture.isOpened():
                    self._mark_disconnected("ບໍ່ສາມາດເປີດ RTSP ໄດ້.")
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
        try:
            jpeg = encode_jpeg(
                frame_bgr, self._jpeg_width, self._jpeg_quality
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


def _open_capture(url: str) -> Any:
    return cv2.VideoCapture(url, cv2.CAP_FFMPEG)
