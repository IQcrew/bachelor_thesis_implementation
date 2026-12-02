"""Times: always with a time zone, stored in UTC as 2025-03-14T10:22:00Z."""
from datetime import datetime, timezone


def require_aware(when):
    if when is not None and when.utcoffset() is None:
        raise ValueError(f"time without a time zone: {when}")


def parse_time(text: str) -> datetime:
    when = datetime.fromisoformat(text)
    require_aware(when)
    return when.astimezone(timezone.utc)


def format_time(when: datetime) -> str:
    require_aware(when)
    return when.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
