"""Core App – Utility Functions."""
import datetime
import logging
from zoneinfo import ZoneInfo
from django.core.exceptions import ObjectDoesNotExist

logger = logging.getLogger("cafems")


PKT = ZoneInfo("Asia/Karachi")
CUTOFF_HOUR = 14  # 2:00 PM
CUTOFF_LEAD_DAYS = 1  # Request must be ≥1 day before start date


def is_before_cutoff(target_date: datetime.date) -> bool:
    """
    Return True if the current PKT datetime is before the cutoff
    for the given target_date.

    Rule (spec §5): Request must be submitted ≥1 day before date_range_start,
    by 2:00 PM Pakistan Standard Time.
    """
    now_pkt = datetime.datetime.now(PKT)
    cutoff_date = target_date - datetime.timedelta(days=CUTOFF_LEAD_DAYS)
    cutoff_dt = datetime.datetime(
        cutoff_date.year, cutoff_date.month, cutoff_date.day,
        CUTOFF_HOUR, 0, 0, tzinfo=PKT
    )
    return now_pkt < cutoff_dt


def get_today_pkt() -> datetime.date:
    """Return today's date in PKT."""
    return datetime.datetime.now(PKT).date()


def get_now_pkt() -> datetime.datetime:
    """Return current datetime in PKT."""
    return datetime.datetime.now(PKT)


def validate_file_upload(file, max_mb: float = 5.0, allowed_types=None):
    """Validate file size and content type for uploaded files."""
    if allowed_types is None:
        allowed_types = ["image/jpeg", "image/png", "image/webp", "image/gif"]

    if file.size > max_mb * 1024 * 1024:
        raise ValueError(f"File size must not exceed {max_mb}MB. Got {file.size / 1024 / 1024:.1f}MB.")

    content_type = getattr(file, "content_type", None)
    if content_type and content_type not in allowed_types:
        raise ValueError(f"File type '{content_type}' is not allowed. Accepted: {', '.join(allowed_types)}")

    return True


def get_user_employee_profile(user):
    """Return the linked Employee profile for `user`, or None if none exists."""
    if not user or not getattr(user, "is_authenticated", False):
        return None
    try:
        return user.employee_profile
    except ObjectDoesNotExist:
        return None


def parse_month_param(value, default=None):
    """Parse a YYYY-MM string into the first day of that month, logging invalid input."""
    if not value:
        return default
    try:
        year, month = map(int, str(value).split("-"))
        return datetime.date(year, month, 1)
    except (ValueError, TypeError, IndexError):
        logger.warning("Invalid month parameter %r; falling back to %s", value, default)
        return default


def parse_date_param(value, default=None):
    """Parse an ISO YYYY-MM-DD date string, logging invalid input."""
    if not value:
        return default
    try:
        return datetime.date.fromisoformat(str(value))
    except (ValueError, TypeError):
        logger.warning("Invalid date parameter %r; falling back to %s", value, default)
        return default
