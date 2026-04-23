"""timetree — Unofficial Python client for the TimeTree web API."""

from .client import TimeTreeClient
from .exceptions import AuthError, NotFoundError, RateLimitError, TimeTreeError
from .models import Calendar, CalendarUser, Event, MemorialDay, User, UserSetting

__all__ = [
    "TimeTreeClient",
    "TimeTreeError",
    "AuthError",
    "NotFoundError",
    "RateLimitError",
    "User",
    "UserSetting",
    "Calendar",
    "CalendarUser",
    "Event",
    "MemorialDay",
]
