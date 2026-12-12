"""Camera connection settings in the local `settings` table (T-085).

`VISAGE_CAMERA_IP/USER/PASSWORD` seed the first values (insert-only in
`init_db`); the camera page can override them. The password is
**write-only**: `public_config()` never includes it.
"""

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.errors import InvalidInputError
from app.models import Setting

CAMERA_IP_KEY = "camera_ip"
CAMERA_USER_KEY = "camera_user"
CAMERA_PASSWORD_KEY = "camera_password"


@dataclass(frozen=True)
class CameraConfig:
    ip: str
    user: str
    password: str


def get_config(db: Session) -> CameraConfig:
    """Read the saved config, falling back to the environment values."""
    return CameraConfig(
        ip=_read(db, CAMERA_IP_KEY, settings.camera_ip),
        user=_read(db, CAMERA_USER_KEY, settings.camera_user),
        password=_read(db, CAMERA_PASSWORD_KEY, settings.camera_password),
    )


def is_configured(config: CameraConfig) -> bool:
    return bool(config.ip.strip() and config.user.strip())


def public_config(db: Session) -> dict:
    """Config safe to return: no password, only `password_set`."""
    config = get_config(db)
    return {
        "ip": config.ip,
        "user": config.user,
        "password_set": bool(config.password),
    }


def update_config(
    db: Session, ip: str, user: str, password: str | None
) -> CameraConfig:
    """Save IP/user and, when provided, a new password."""
    ip = ip.strip()
    user = user.strip()
    if not ip or not user:
        raise InvalidInputError("IP ແລະ ຊື່ຜູ້ໃຊ້ຕ້ອງບໍ່ຫວ່າງ.")
    _set(db, CAMERA_IP_KEY, ip)
    _set(db, CAMERA_USER_KEY, user)
    if password:
        _set(db, CAMERA_PASSWORD_KEY, password)
    db.commit()
    return get_config(db)


def _read(db: Session, key: str, fallback: str) -> str:
    row = db.get(Setting, key)
    return row.value if row is not None else fallback


def _set(db: Session, key: str, value: str) -> None:
    row = db.get(Setting, key)
    if row is None:
        db.add(Setting(key=key, value=value))
    else:
        row.value = value
