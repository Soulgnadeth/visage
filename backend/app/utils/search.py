"""Shared helpers for history search (`query?`, T-118; AD-33)."""

from app.core.errors import InvalidInputError

MAX_QUERY_LENGTH = 100
LIKE_ESCAPE = "\\"


def normalize_query(query: str | None) -> str | None:
    """Trim a search query; blank becomes no filter, >100 chars is 422."""
    if query is None:
        return None
    cleaned = query.strip()
    if not cleaned:
        return None
    if len(cleaned) > MAX_QUERY_LENGTH:
        raise InvalidInputError(
            f"ຄຳຄົ້ນຫາຍາວເກີນ {MAX_QUERY_LENGTH} ຕົວອັກສອນ."
        )
    return cleaned


def like_pattern(query: str) -> str:
    """Build a `%...%` LIKE pattern with `%`, `_` and `\\` escaped."""
    escaped = (
        query.replace("\\", "\\\\")
        .replace("%", "\\%")
        .replace("_", "\\_")
    )
    return f"%{escaped}%"
