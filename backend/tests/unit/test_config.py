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
    assert settings.video_sample_fps == 1
    assert settings.model_name == "buffalo_s"
    assert settings.cors_origin == "http://localhost:5173"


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
        "VISAGE_CORS_ORIGIN=http://localhost:9999\n",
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


def test_environment_variables_override_defaults(monkeypatch):
    monkeypatch.setenv("VISAGE_MAX_FACES", "7")
    monkeypatch.setenv("VISAGE_MODEL_NAME", "buffalo_l")

    settings = Settings(_env_file=None)

    assert settings.max_faces == 7
    assert settings.model_name == "buffalo_l"
