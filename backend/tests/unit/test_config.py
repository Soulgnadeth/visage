"""Tests for `app.core.config` (T-010)."""

from pathlib import Path

from app.core.config import Settings

VISAGE_VARS = (
    "VISAGE_DB_PATH",
    "VISAGE_STORAGE_DIR",
    "VISAGE_MAX_UPLOAD_MB",
    "VISAGE_MAX_FACES",
    "VISAGE_MAX_VIDEO_MB",
    "VISAGE_MAX_VIDEO_SECONDS",
    "VISAGE_VIDEO_SAMPLE_FPS",
    "VISAGE_MODEL_NAME",
    "VISAGE_CORS_ORIGIN",
    "VISAGE_CAMERA_IP",
    "VISAGE_CAMERA_USER",
    "VISAGE_CAMERA_PASSWORD",
    "VISAGE_CAMERA_RTSP_PORT",
    "VISAGE_CAMERA_RTSP_PATH",
    "VISAGE_CAMERA_ONVIF_PORT",
    "VISAGE_CAMERA_DETECT_INTERVAL_SECONDS",
    "VISAGE_CAMERA_JPEG_WIDTH",
    "VISAGE_CAMERA_PTZ_SPEED",
    "VISAGE_WEBCAM_INDEX",
)


def test_defaults_when_nothing_is_configured(monkeypatch):
    for name in VISAGE_VARS:
        monkeypatch.delenv(name, raising=False)

    settings = Settings(_env_file=None)

    assert settings.db_path == Path("storage/visage.db")
    assert settings.storage_dir == Path("storage")
    assert settings.max_upload_mb == 10
    assert settings.max_faces == 50
    assert settings.max_video_mb == 100
    assert settings.max_video_seconds == 30
    assert settings.video_sample_fps == 3
    assert settings.model_name == "buffalo_s"
    assert settings.cors_origin == "http://localhost:5173"
    assert settings.camera_ip == ""
    assert settings.camera_user == ""
    assert settings.camera_password == ""
    assert settings.camera_rtsp_port == 554
    assert settings.camera_rtsp_path == "/h264Preview_01_sub"
    assert settings.camera_onvif_port == 8000
    assert settings.camera_detect_interval_seconds == 0.4
    assert settings.camera_jpeg_width == 640
    assert settings.camera_ptz_speed == 0.6
    assert settings.webcam_index == 0


def test_values_are_read_from_dotenv_file(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "VISAGE_DB_PATH=data/test.db\n"
        "VISAGE_STORAGE_DIR=data/files\n"
        "VISAGE_MAX_UPLOAD_MB=5\n"
        "VISAGE_MAX_FACES=12\n"
        "VISAGE_MAX_VIDEO_MB=40\n"
        "VISAGE_MAX_VIDEO_SECONDS=15\n"
        "VISAGE_VIDEO_SAMPLE_FPS=2\n"
        "VISAGE_MODEL_NAME=buffalo_l\n"
        "VISAGE_CORS_ORIGIN=http://localhost:9999\n"
        "VISAGE_CAMERA_IP=10.0.0.9\n"
        "VISAGE_CAMERA_USER=admin\n"
        "VISAGE_CAMERA_PASSWORD=secret\n"
        "VISAGE_CAMERA_RTSP_PORT=8554\n"
        "VISAGE_CAMERA_RTSP_PATH=/main\n"
        "VISAGE_CAMERA_ONVIF_PORT=8080\n"
        "VISAGE_CAMERA_DETECT_INTERVAL_SECONDS=2.5\n"
        "VISAGE_CAMERA_JPEG_WIDTH=480\n"
        "VISAGE_CAMERA_PTZ_SPEED=0.4\n"
        "VISAGE_WEBCAM_INDEX=2\n",
        encoding="utf-8",
    )

    settings = Settings(_env_file=env_file)

    assert settings.db_path == Path("data/test.db")
    assert settings.storage_dir == Path("data/files")
    assert settings.max_upload_mb == 5
    assert settings.max_faces == 12
    assert settings.max_video_mb == 40
    assert settings.max_video_seconds == 15
    assert settings.video_sample_fps == 2
    assert settings.model_name == "buffalo_l"
    assert settings.cors_origin == "http://localhost:9999"
    assert settings.camera_ip == "10.0.0.9"
    assert settings.camera_user == "admin"
    assert settings.camera_password == "secret"
    assert settings.camera_rtsp_port == 8554
    assert settings.camera_rtsp_path == "/main"
    assert settings.camera_onvif_port == 8080
    assert settings.camera_detect_interval_seconds == 2.5
    assert settings.camera_jpeg_width == 480
    assert settings.camera_ptz_speed == 0.4
    assert settings.webcam_index == 2


def test_environment_variables_override_defaults(monkeypatch):
    monkeypatch.setenv("VISAGE_MAX_FACES", "7")
    monkeypatch.setenv("VISAGE_MODEL_NAME", "buffalo_l")
    monkeypatch.setenv("VISAGE_CAMERA_IP", "10.0.0.2")

    settings = Settings(_env_file=None)

    assert settings.max_faces == 7
    assert settings.model_name == "buffalo_l"
    assert settings.camera_ip == "10.0.0.2"
