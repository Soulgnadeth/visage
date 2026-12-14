"""Video decoding and frame sampling (T-071; AD-14, AD-15).

Videos are decoded with OpenCV and sampled at a fixed configurable rate
(default 3 fps, `VISAGE_VIDEO_SAMPLE_FPS`), so a 30 s clip costs about
90 inferences instead of 900. Sampled frames are converted to RGB and
downscaled to the detection size used for photos (AD-07). This module
only decodes and samples; analysis, matching and persistence belong to
T-072.
"""

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

from app.core.errors import (
    FileTooLargeError,
    UnsupportedMediaError,
    VideoTooLongError,
)
from app.utils.image_utils import DETECT_LONG_SIDE

_BAD_VIDEO = "ວິດີໂອນີ້ບໍ່ສາມາດຖອດລະຫັດໄດ້."


@dataclass(frozen=True)
class VideoMeta:
    """Container metadata read before sampling."""

    duration_ms: int
    fps: float
    width: int
    height: int
    frame_count: int


@dataclass(frozen=True)
class SampledFrame:
    """One sampled frame as an RGB uint8 array (long side ≤ 1600 px)."""

    time_ms: int
    image: np.ndarray


def check_video_size(size_bytes: int, max_mb: int) -> None:
    """Reject uploads above the configured MB limit (FR-019)."""
    if size_bytes > max_mb * 1024 * 1024:
        raise FileTooLargeError(f"ໄຟລ໌ໃຫຍ່ເກີນ {max_mb} MB.")


def probe_video(path: Path, max_seconds: int) -> VideoMeta:
    """Read duration/fps/geometry; reject undecodable or too-long clips."""
    capture = cv2.VideoCapture(str(path))
    try:
        if not capture.isOpened():
            raise UnsupportedMediaError(_BAD_VIDEO)
        fps = float(capture.get(cv2.CAP_PROP_FPS) or 0.0)
        frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
        if fps <= 0 or frame_count <= 0 or width <= 0 or height <= 0:
            raise UnsupportedMediaError(_BAD_VIDEO)
        duration_ms = round(frame_count / fps * 1000)
    finally:
        capture.release()

    if duration_ms > max_seconds * 1000:
        raise VideoTooLongError(f"ວິດີໂອຍາວເກີນ {max_seconds} ວິນາທີ.")
    return VideoMeta(duration_ms, fps, width, height, frame_count)


def iter_sample_frames(
    path: Path,
    sample_fps: int,
    long_side: int = DETECT_LONG_SIDE,
) -> Iterator[SampledFrame]:
    """Yield one RGB frame per `1 / sample_fps` seconds, in order."""
    if sample_fps <= 0:
        raise ValueError("sample_fps must be positive")
    capture = cv2.VideoCapture(str(path))
    try:
        if not capture.isOpened():
            raise UnsupportedMediaError(_BAD_VIDEO)
        fps = float(capture.get(cv2.CAP_PROP_FPS) or 0.0)
        if fps <= 0:
            raise UnsupportedMediaError(_BAD_VIDEO)
        step = fps / sample_fps
        next_sample = 0.0
        index = 0
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            if index + 1e-9 >= next_sample:
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                yield SampledFrame(
                    time_ms=round(index / fps * 1000),
                    image=_resize_long_side(rgb, long_side),
                )
                next_sample += step
            index += 1
    finally:
        capture.release()


def _resize_long_side(image: np.ndarray, long_side: int) -> np.ndarray:
    height, width = image.shape[:2]
    longest = max(width, height)
    if longest <= long_side:
        return image
    scale = long_side / longest
    size = (max(1, round(width * scale)), max(1, round(height * scale)))
    return cv2.resize(image, size, interpolation=cv2.INTER_AREA)
