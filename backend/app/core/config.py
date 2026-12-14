"""Application settings loaded from `backend/.env` (T-010).

Every setting maps to one `VISAGE_*` environment variable, e.g.
`db_path` <- `VISAGE_DB_PATH`. Defaults match `.env.example`, so the app
also runs without a `.env` file. Relative paths are resolved against the
backend folder that later services use as their working root.
"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = BACKEND_DIR / ".env"


class Settings(BaseSettings):
    """All `VISAGE_*` settings (see `backend/.env.example`)."""

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        env_prefix="VISAGE_",
        extra="ignore",
    )

    db_path: Path = Path("storage/visage.db")
    storage_dir: Path = Path("storage")
    max_upload_mb: int = 10
    max_faces: int = 50
    max_video_mb: int = 100
    max_video_seconds: int = 30
    video_sample_fps: int = 3
    model_name: str = "buffalo_s"
    cors_origin: str = "http://localhost:5173"
    camera_ip: str = ""
    camera_user: str = ""
    camera_password: str = ""
    camera_rtsp_port: int = 554
    camera_rtsp_path: str = "/h264Preview_01_sub"
    camera_onvif_port: int = 8000
    camera_detect_interval_seconds: float = 0.4
    camera_jpeg_width: int = 640
    camera_ptz_speed: float = 0.6
    webcam_index: int = 0


settings = Settings()
