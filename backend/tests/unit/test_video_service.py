"""Tests for `app.services.video_service` (T-071)."""

from pathlib import Path

import cv2
import numpy as np
import pytest

from app.core.errors import (
    FileTooLargeError,
    UnsupportedMediaError,
    VideoTooLongError,
)
from app.services.video_service import (
    check_video_size,
    iter_sample_frames,
    probe_video,
)

WIDTH, HEIGHT = 160, 120


def write_clip(path: Path, seconds: float, fps: int = 10) -> None:
    writer = cv2.VideoWriter(
        str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (WIDTH, HEIGHT)
    )
    assert writer.isOpened()
    for index in range(round(seconds * fps)):
        frame = np.zeros((HEIGHT, WIDTH, 3), np.uint8)
        frame[:, :] = (index * 7 % 255, 40, 200)  # BGR
        writer.write(frame)
    writer.release()


@pytest.fixture
def clip(tmp_path):
    path = tmp_path / "clip.mp4"
    write_clip(path, seconds=2.0)
    return path


def test_probe_reads_metadata(clip):
    meta = probe_video(clip, max_seconds=30)

    assert meta.fps == pytest.approx(10.0)
    assert meta.frame_count == 20
    assert meta.duration_ms == pytest.approx(2000, abs=100)
    assert (meta.width, meta.height) == (WIDTH, HEIGHT)


def test_probe_rejects_long_video(clip):
    with pytest.raises(VideoTooLongError):
        probe_video(clip, max_seconds=1)


def test_probe_rejects_non_video(tmp_path):
    path = tmp_path / "not-a-video.mp4"
    path.write_bytes(b"definitely not a video")

    with pytest.raises(UnsupportedMediaError):
        probe_video(path, max_seconds=30)


def test_sampling_yields_one_frame_per_second(clip):
    frames = list(iter_sample_frames(clip, sample_fps=1))

    assert len(frames) == 2
    assert [frame.time_ms for frame in frames] == [0, 1000]
    assert frames[0].image.shape == (HEIGHT, WIDTH, 3)
    assert frames[0].image.dtype == np.uint8


def test_higher_sample_rate_yields_more_frames(clip):
    frames = list(iter_sample_frames(clip, sample_fps=2))

    assert len(frames) == 4
    assert [frame.time_ms for frame in frames] == [0, 500, 1000, 1500]


def test_sampled_frames_are_rgb(clip):
    frame = next(iter_sample_frames(clip, sample_fps=1)).image
    red, green, blue = (int(value) for value in frame[0, 0])

    assert red > blue
    assert red > green


def test_frames_are_downscaled_to_the_detection_size(tmp_path):
    path = tmp_path / "big.mp4"
    writer = cv2.VideoWriter(
        str(path),
        cv2.VideoWriter_fourcc(*"mp4v"),
        10,
        (1920, 1080),
    )
    assert writer.isOpened()
    writer.write(np.zeros((1080, 1920, 3), np.uint8))
    writer.release()

    frame = next(iter_sample_frames(path, sample_fps=1)).image

    assert max(frame.shape[:2]) <= 1600


def test_invalid_sample_rate_is_rejected(clip):
    with pytest.raises(ValueError):
        list(iter_sample_frames(clip, sample_fps=0))


def test_size_limit():
    check_video_size(1024 * 1024, max_mb=1)

    with pytest.raises(FileTooLargeError):
        check_video_size(1024 * 1024 + 1, max_mb=1)
