"""Timezone conversions and date-time sorting utilities."""

from datetime import datetime, timezone
import pytz


def now_utc() -> str:
    """Return current UTC time as ISO 8601 string."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_utc(iso_str: str) -> datetime:
    """Parse an ISO 8601 UTC string into a timezone-aware datetime."""
    if iso_str.endswith("Z"):
        iso_str = iso_str[:-1] + "+00:00"
    return datetime.fromisoformat(iso_str).astimezone(timezone.utc)


def to_local(iso_str: str, tz_name: str) -> str:
    """
    Convert a UTC ISO 8601 string to a human-readable local time string.

    tz_name accepts IANA timezone names (e.g. 'Asia/Kolkata') or
    offset strings like 'UTC+5:30'.
    """
    dt_utc = parse_utc(iso_str)
    try:
        local_tz = _resolve_timezone(tz_name)
        dt_local = dt_utc.astimezone(local_tz)
        return dt_local.strftime("%Y-%m-%d %H:%M:%S %Z")
    except Exception:
        # Fall back to UTC display if timezone cannot be resolved
        return dt_utc.strftime("%Y-%m-%d %H:%M:%S UTC")


def _resolve_timezone(tz_name: str):
    """Resolve a timezone name or UTC offset string to a pytz timezone."""
    # Try direct IANA name first
    try:
        return pytz.timezone(tz_name)
    except pytz.UnknownTimeZoneError:
        pass

    # Handle offset strings like "UTC+5:30" or "UTC-4"
    tz_name = tz_name.strip().upper()
    for prefix in ("UTC+", "UTC-"):
        if tz_name.startswith(prefix):
            sign = 1 if "+" in prefix else -1
            offset_str = tz_name[len(prefix):]
            parts = offset_str.split(":")
            hours = int(parts[0])
            minutes = int(parts[1]) if len(parts) > 1 else 0
            total_minutes = sign * (hours * 60 + minutes)
            # Map to a fixed-offset pytz timezone
            from datetime import timedelta
            fixed = timezone(timedelta(minutes=total_minutes))
            return fixed

    raise ValueError(f"Unknown timezone: {tz_name}")


def sort_by_due_date(tasks: list[dict], ascending: bool = True) -> list[dict]:
    """
    Sort tasks by due_date (UTC). Tasks without a due_date are placed last.
    """
    def sort_key(task):
        due = task.get("due_date")
        if not due:
            # Sentinel: push to end
            return datetime.max.replace(tzinfo=timezone.utc)
        return parse_utc(due)

    return sorted(tasks, key=sort_key, reverse=not ascending)
