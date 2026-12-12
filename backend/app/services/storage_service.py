"""UUID-named image files on disk (T-017; AD-12, NFR-004, NFR-006, NFR-010).

All paths returned to callers are relative to the storage root and use
forward slashes, e.g. ``uploads/3f...c1.jpg``. The `/media` static mount
serves the same relative paths as URLs. Files are re-encoded as JPEG.
"""

import uuid
from collections.abc import Iterable
from pathlib import Path

from PIL import Image

from app.core.config import BACKEND_DIR, settings

VIDEO_SUFFIXES = {".mp4", ".webm", ".mov"}


class StorageService:
    """Save, delete and address image files under the storage folder."""

    def __init__(self, storage_dir: Path | None = None):
        if storage_dir is None:
            storage_dir = settings.storage_dir
            if not storage_dir.is_absolute():
                storage_dir = BACKEND_DIR / storage_dir
        self.root = Path(storage_dir)

    # -- saving (server-generated names) ---------------------------------

    def save_analysis_image(self, image: Image.Image) -> str:
        return self._save_jpeg(image, f"uploads/{uuid.uuid4().hex}.jpg")

    def save_analysis_thumbnail(self, image: Image.Image) -> str:
        return self._save_jpeg(image, f"thumbs/a_{uuid.uuid4().hex}.jpg")

    def save_reference_image(self, person_id: int, image: Image.Image) -> str:
        name = f"{uuid.uuid4().hex}.jpg"
        return self._save_jpeg(image, f"references/{person_id}/{name}")

    def save_reference_thumbnail(self, image: Image.Image) -> str:
        return self._save_jpeg(image, f"thumbs/r_{uuid.uuid4().hex}.jpg")

    def save_video(self, data: bytes, suffix: str = ".mp4") -> str:
        """Store the uploaded video unchanged (Phase 11; AD-15)."""
        if suffix.lower() not in VIDEO_SUFFIXES:
            suffix = ".mp4"
        return self._save_bytes(
            data, f"videos/{uuid.uuid4().hex}{suffix.lower()}"
        )

    def save_video_poster(self, image: Image.Image) -> str:
        return self._save_jpeg(image, f"thumbs/va_{uuid.uuid4().hex}.jpg")

    def save_video_crop(self, image: Image.Image) -> str:
        return self._save_jpeg(image, f"thumbs/v_{uuid.uuid4().hex}.jpg")

    def save_session_crop(
        self, image: Image.Image, session_id: int
    ) -> str:
        """Best face crop of a recognized person in a camera session."""
        name = f"{uuid.uuid4().hex}.jpg"
        return self._save_jpeg(image, f"sessions/{session_id}/{name}")

    def save_session_frame(
        self, image: Image.Image, session_id: int
    ) -> str:
        """Full camera frame at the best-similarity moment."""
        name = f"f_{uuid.uuid4().hex}.jpg"
        return self._save_jpeg(image, f"sessions/{session_id}/{name}")

    def _save_bytes(self, data: bytes, relative_path: str) -> str:
        target = self._absolute(relative_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            target.write_bytes(data)
        except OSError:
            target.unlink(missing_ok=True)
            raise
        return relative_path

    def _save_jpeg(
        self, image: Image.Image, relative_path: str, quality: int = 90
    ) -> str:
        target = self._absolute(relative_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        if image.mode != "RGB":
            image = image.convert("RGB")
        try:
            image.save(target, format="JPEG", quality=quality)
        except OSError:
            target.unlink(missing_ok=True)
            raise
        return relative_path

    # -- deleting and URLs ------------------------------------------------

    def delete(self, relative_path: str) -> None:
        """Delete one file; missing files are ignored (idempotent)."""
        self._absolute(relative_path).unlink(missing_ok=True)

    def delete_many(self, relative_paths: Iterable[str]) -> None:
        """Best-effort cleanup for a failed transaction (NFR-010)."""
        for relative_path in relative_paths:
            self.delete(relative_path)

    def url_for(self, relative_path: str) -> str:
        """URL served by the `/media` static mount."""
        return f"/media/{Path(relative_path).as_posix()}"

    def _absolute(self, relative_path: str) -> Path:
        root = self.root.resolve()
        path = (root / relative_path).resolve()
        if not path.is_relative_to(root):
            raise ValueError(f"Path escapes the storage folder: {relative_path}")
        return path
