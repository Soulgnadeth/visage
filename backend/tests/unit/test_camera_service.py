"""Tests for `app.services.camera_service` (T-076)."""

import time
from collections.abc import Callable

import cv2
import httpx
import numpy as np
import pytest

from app.core.errors import CameraUnavailableError
from app.services import camera_service
from app.services.camera_service import (
    CameraStream,
    OnvifPtzClient,
    OverlayBox,
    _open_webcam_capture,
    build_rtsp_url,
    draw_overlays,
    encode_jpeg,
)

SERVICES_XML = """<?xml version="1.0" encoding="UTF-8"?>
<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope">
<s:Body>
<tds:GetServicesResponse xmlns:tds="http://www.onvif.org/ver10/device/wsdl">
<tds:Service>
<tds:Namespace>http://www.onvif.org/ver10/media/wsdl</tds:Namespace>
<tds:XAddr>http://camera/onvif/media_service</tds:XAddr>
</tds:Service>
<tds:Service>
<tds:Namespace>http://www.onvif.org/ver20/ptz/wsdl</tds:Namespace>
<tds:XAddr>http://camera/onvif/ptz_service</tds:XAddr>
</tds:Service>
</tds:GetServicesResponse>
</s:Body></s:Envelope>"""

PROFILES_XML = """<?xml version="1.0" encoding="UTF-8"?>
<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope">
<s:Body>
<trt:GetProfilesResponse
 xmlns:trt="http://www.onvif.org/ver10/media/wsdl">
<trt:Profiles token="000" fixed="true">
<tt:Name xmlns:tt="http://www.onvif.org/ver10/schema">Profile_1</tt:Name>
</trt:Profiles>
</trt:GetProfilesResponse>
</s:Body></s:Envelope>"""

NO_PROFILES_XML = """<?xml version="1.0" encoding="UTF-8"?>
<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope">
<s:Body>
<trt:GetProfilesResponse
 xmlns:trt="http://www.onvif.org/ver10/media/wsdl"/>
</s:Body></s:Envelope>"""

OK_XML = (
    '<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope">'
    "<s:Body/></s:Envelope>"
)


class FakeCapture:
    """Minimal `cv2.VideoCapture` stand-in for the stream tests."""

    def __init__(self, frames=None, opened=True, delay=0.001):
        self._frames = list(frames or [])
        self._opened = opened
        self._delay = delay
        self._index = 0
        self.released = False

    def isOpened(self) -> bool:
        return self._opened

    def read(self):
        time.sleep(self._delay)
        if self._index >= len(self._frames):
            return False, None
        frame = self._frames[self._index]
        self._index += 1
        return True, frame

    def release(self) -> None:
        self.released = True


def _wait_until(predicate: Callable[[], bool], timeout: float = 2.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.01)
    return predicate()


def _red_frame(height: int = 48, width: int = 64) -> np.ndarray:
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    frame[:, :, 2] = 255  # red in BGR
    return frame


def test_build_rtsp_url_percent_encodes_credentials():
    url = build_rtsp_url(
        "192.168.0.201", 554, "admin", "p@ss:word", "/stream"
    )
    assert url == (
        "rtsp://admin:p%40ss%3Aword@192.168.0.201:554/stream"
    )


def test_build_rtsp_url_without_credentials_adds_slash():
    url = build_rtsp_url("10.0.0.5", 8554, "", "", "live")
    assert url == "rtsp://10.0.0.5:8554/live"


def test_build_rtsp_url_requires_ip():
    with pytest.raises(CameraUnavailableError):
        build_rtsp_url("")


def test_encode_jpeg_downscales_to_requested_width():
    data = encode_jpeg(_red_frame(90, 180), width=60)
    assert data.startswith(b"\xff\xd8")
    decoded = cv2.imdecode(
        np.frombuffer(data, dtype=np.uint8), cv2.IMREAD_COLOR
    )
    assert decoded.shape[:2] == (30, 60)


def test_camera_stream_publishes_rgb_frame_and_jpeg():
    capture = FakeCapture([_red_frame()])
    stream = CameraStream(
        "rtsp://camera/stream",
        jpeg_width=32,
        capture_factory=lambda _: capture,
        reconnect_delay=0.01,
    )
    stream.start()
    try:
        assert _wait_until(lambda: stream.frame_id >= 1)
        frame_id, rgb = stream.latest_frame()
        assert rgb is not None
        assert rgb.shape == (48, 64, 3)
        assert tuple(rgb[0, 0]) == (255, 0, 0)
        jpeg_id, jpeg = stream.latest_jpeg()
        assert jpeg_id == frame_id
        assert jpeg is not None and jpeg.startswith(b"\xff\xd8")
    finally:
        stream.stop()
    assert capture.released
    assert stream.connected is False


def test_camera_stream_reconnects_after_open_failure():
    failed = FakeCapture(opened=False)
    working = FakeCapture([_red_frame()])
    captures = iter([failed, working])
    stream = CameraStream(
        "rtsp://camera/stream",
        capture_factory=lambda _: next(captures, working),
        reconnect_delay=0.01,
    )
    stream.start()
    try:
        assert _wait_until(lambda: stream.frame_id >= 1)
        assert stream.latest_frame()[1] is not None
    finally:
        stream.stop()
    assert failed.released
    assert working.released


def test_camera_stream_reports_open_failure():
    stream = CameraStream(
        "rtsp://camera/stream",
        capture_factory=lambda _: FakeCapture(opened=False),
        reconnect_delay=0.01,
    )
    stream.start()
    try:
        assert _wait_until(lambda: stream.last_error is not None)
        assert stream.connected is False
    finally:
        stream.stop()


def test_camera_stream_stop_without_start_is_safe():
    stream = CameraStream("rtsp://camera/stream")
    stream.stop()
    assert stream.connected is False


def test_camera_stream_accepts_webcam_index_source():
    capture = FakeCapture([_red_frame()])
    seen: list[object] = []

    def factory(source):
        seen.append(source)
        return capture

    stream = CameraStream(1, capture_factory=factory, reconnect_delay=0.01)
    stream.start()
    try:
        assert _wait_until(lambda: stream.frame_id >= 1)
        assert stream.latest_frame()[1] is not None
    finally:
        stream.stop()
    assert seen and seen[0] == 1
    assert capture.released


def test_draw_overlays_marks_known_and_unknown_without_mutating():
    frame = np.zeros((48, 64, 3), dtype=np.uint8)
    overlays = [
        OverlayBox(8, 12, 24, 16, "Ada · 90%", known=True),
        OverlayBox(40, 4, 16, 16, "ບໍ່ຮູ້ຈັກ", known=False),
    ]
    out = draw_overlays(frame, overlays)
    assert out.shape == frame.shape
    assert frame.sum() == 0
    assert tuple(out[12, 8]) == (94, 197, 34)
    assert tuple(out[4, 40]) == (68, 68, 239)


def test_draw_overlays_falls_back_to_opencv_without_font(monkeypatch):
    monkeypatch.setattr(camera_service, "_load_lao_font", lambda size: None)
    frame = np.zeros((48, 64, 3), dtype=np.uint8)
    out = draw_overlays(
        frame, [OverlayBox(4, 8, 20, 16, "Unknown", known=False)]
    )
    assert tuple(out[8, 4]) == (68, 68, 239)
    assert out.sum() > 0


def test_camera_stream_draws_overlays_only_in_jpeg():
    capture = FakeCapture([_red_frame(), _red_frame()])
    stream = CameraStream(
        "rtsp://camera/stream",
        jpeg_width=0,
        capture_factory=lambda _: capture,
        reconnect_delay=0.01,
    )
    stream.set_overlays([OverlayBox(4, 4, 10, 10, "Ada", True)], (64, 48))
    stream.start()
    try:
        assert _wait_until(lambda: stream.frame_id >= 1)
        _, jpeg = stream.latest_jpeg()
        decoded = cv2.imdecode(
            np.frombuffer(jpeg, dtype=np.uint8), cv2.IMREAD_COLOR
        ).astype(int)
        green_dominant = (decoded[:, :, 1] > decoded[:, :, 2] + 30) & (
            decoded[:, :, 1] > decoded[:, :, 0] + 30
        )
        assert green_dominant.any()
        _, rgb = stream.latest_frame()
        assert tuple(rgb[4, 4]) == (255, 0, 0)
    finally:
        stream.stop()
    assert stream._overlays == []


def test_camera_stream_skips_overlay_for_other_frame_size():
    capture = FakeCapture([_red_frame(), _red_frame()])
    stream = CameraStream(
        "rtsp://camera/stream",
        jpeg_width=0,
        capture_factory=lambda _: capture,
        reconnect_delay=0.01,
    )
    stream.set_overlays([OverlayBox(4, 4, 10, 10, "Ada", True)], (100, 100))
    stream.start()
    try:
        assert _wait_until(lambda: stream.frame_id >= 1)
        _, jpeg = stream.latest_jpeg()
        decoded = cv2.imdecode(
            np.frombuffer(jpeg, dtype=np.uint8), cv2.IMREAD_COLOR
        ).astype(int)
        green_dominant = (decoded[:, :, 1] > decoded[:, :, 2] + 30) & (
            decoded[:, :, 1] > decoded[:, :, 0] + 30
        )
        assert not green_dominant.any()
        blue, green, red = (int(v) for v in decoded[4, 4])
        assert red > 180 and green < 80 and blue < 80
    finally:
        stream.stop()


def test_open_webcam_capture_falls_back_after_failed_backend(monkeypatch):
    failed = FakeCapture(opened=False)
    working = FakeCapture(opened=True)
    calls: list[tuple] = []

    def fake_video_capture(index, backend=cv2.CAP_ANY):
        calls.append((index, backend))
        return failed if len(calls) == 1 else working

    monkeypatch.setattr(cv2, "VideoCapture", fake_video_capture)
    capture = _open_webcam_capture(2)
    assert capture is working
    assert calls[0][0] == 2
    assert failed.released is True


def test_onvif_move_and_stop_discover_services():
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if request.url.path == "/onvif/device_service":
            return httpx.Response(200, text=SERVICES_XML)
        if request.url.path == "/onvif/media_service":
            return httpx.Response(200, text=PROFILES_XML)
        return httpx.Response(200, text=OK_XML)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    ptz = OnvifPtzClient(
        "camera", 8000, "admin", "secret", client=client
    )
    ptz.move("right", 0.5)
    ptz.stop()
    client.close()

    assert [request.url.path for request in requests] == [
        "/onvif/device_service",
        "/onvif/media_service",
        "/onvif/ptz_service",
        "/onvif/ptz_service",
    ]
    move_body = requests[2].content.decode("utf-8")
    assert "ContinuousMove" in move_body
    assert 'x="0.5"' in move_body
    assert 'y="0"' in move_body
    assert "PasswordDigest" in move_body
    assert "secret" not in move_body
    assert "Stop" in requests[3].content.decode("utf-8")


def test_onvif_uses_explicit_services_and_direction():
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, text=OK_XML)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    ptz = OnvifPtzClient(
        "camera",
        8000,
        "admin",
        "secret",
        client=client,
        media_service="http://camera/onvif/media_service",
        ptz_service="http://camera/onvif/ptz_service",
        profile_token="007",
    )
    ptz.move("up", 0.7)
    client.close()

    assert len(requests) == 1
    body = requests[0].content.decode("utf-8")
    assert "007" in body
    assert 'x="0"' in body
    assert 'y="0.7"' in body


def test_onvif_zero_speed_sends_stop():
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, text=OK_XML)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    ptz = OnvifPtzClient(
        "camera",
        8000,
        "admin",
        "secret",
        client=client,
        media_service="http://camera/onvif/media_service",
        ptz_service="http://camera/onvif/ptz_service",
        profile_token="000",
    )
    ptz.move("left", 0.0)
    client.close()

    assert "Stop" in requests[0].content.decode("utf-8")


def test_onvif_rejects_unknown_direction():
    ptz = OnvifPtzClient("camera", 8000, "admin", "secret")
    try:
        with pytest.raises(ValueError):
            ptz.move("sideways")
    finally:
        ptz.close()


def test_onvif_http_error_raises_camera_unavailable():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, text="error")

    client = httpx.Client(transport=httpx.MockTransport(handler))
    ptz = OnvifPtzClient(
        "camera",
        8000,
        "admin",
        "secret",
        client=client,
        media_service="http://camera/onvif/media_service",
        ptz_service="http://camera/onvif/ptz_service",
        profile_token="000",
    )
    try:
        with pytest.raises(CameraUnavailableError):
            ptz.stop()
    finally:
        client.close()


def test_onvif_connection_error_raises_camera_unavailable():
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("boom", request=request)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    ptz = OnvifPtzClient(
        "camera",
        8000,
        "admin",
        "secret",
        client=client,
        media_service="http://camera/onvif/media_service",
        ptz_service="http://camera/onvif/ptz_service",
        profile_token="000",
    )
    try:
        with pytest.raises(CameraUnavailableError):
            ptz.stop()
    finally:
        client.close()


def test_onvif_missing_profile_raises_camera_unavailable():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text=NO_PROFILES_XML)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    ptz = OnvifPtzClient(
        "camera",
        8000,
        "admin",
        "secret",
        client=client,
        media_service="http://camera/onvif/media_service",
        ptz_service="http://camera/onvif/ptz_service",
    )
    try:
        with pytest.raises(CameraUnavailableError):
            ptz.stop()
    finally:
        client.close()


def test_onvif_requires_host():
    with pytest.raises(CameraUnavailableError):
        OnvifPtzClient("")
