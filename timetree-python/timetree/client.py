"""
TimeTree unofficial Python client.

Authentication flow
-------------------
1. GET https://timetreeapp.com/signin  →  extract CSRF token from <meta> tag
2. PUT /api/v1/auth/email/signin       →  log in with email + password
3. All subsequent requests carry the session Cookie and x-csrf-token header.
"""
from __future__ import annotations

import re
import uuid
from datetime import datetime, timezone
from typing import Any

import requests

from .exceptions import AuthError, NotFoundError, RateLimitError, TimeTreeError
from .models import (
    Calendar,
    CalendarUser,
    Event,
    MemorialDay,
    User,
    UserSetting,
)

_BASE = "https://timetreeapp.com"
_HEADERS = {
    "x-timetreea": "web/2.1.0/ja",
    "content-type": "application/json",
}


def _raise_for_status(resp: requests.Response) -> None:
    code = resp.status_code
    if code == 200 or code == 204:
        return
    try:
        msg = resp.json()
    except Exception:
        msg = resp.text
    if code == 400 or code == 401 or code == 403:
        raise AuthError(str(msg), status_code=code)
    if code == 404:
        raise NotFoundError(str(msg), status_code=code)
    if code == 429:
        raise RateLimitError(str(msg), status_code=code)
    raise TimeTreeError(str(msg), status_code=code)


class TimeTreeClient:
    """Unofficial client for the TimeTree web API.

    Usage::

        client = TimeTreeClient()
        client.signin("you@example.com", "yourpassword")
        calendars = client.get_calendars()
    """

    def __init__(self) -> None:
        self._session = requests.Session()
        self._session.headers.update(_HEADERS)
        self._csrf_token: str = ""
        self._device_uuid: str = str(uuid.uuid4()).replace("-", "")

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _get_csrf_token(self) -> str:
        """Load the signin page and extract the CSRF token from the meta tag."""
        resp = self._session.get(f"{_BASE}/signin?locale=ja")
        resp.raise_for_status()
        match = re.search(
            r'<meta\s+name=["\']csrf-token["\']\s+content=["\'](.*?)["\']',
            resp.text,
        )
        if not match:
            raise TimeTreeError("CSRF token not found in signin page.")
        return match.group(1)

    def _set_csrf(self, token: str) -> None:
        self._csrf_token = token
        self._session.headers["x-csrf-token"] = token

    def _get(self, path: str, **kwargs: Any) -> Any:
        resp = self._session.get(f"{_BASE}{path}", **kwargs)
        _raise_for_status(resp)
        if resp.status_code == 204:
            return {}
        return resp.json()

    def _put(self, path: str, json: Any = None, **kwargs: Any) -> Any:
        resp = self._session.put(f"{_BASE}{path}", json=json, **kwargs)
        _raise_for_status(resp)
        if resp.status_code == 204:
            return {}
        return resp.json()

    def _post(self, path: str, json: Any = None, **kwargs: Any) -> Any:
        resp = self._session.post(f"{_BASE}{path}", json=json, **kwargs)
        _raise_for_status(resp)
        if resp.status_code == 204:
            return {}
        return resp.json()

    def _delete(self, path: str, json: Any = None, **kwargs: Any) -> Any:
        resp = self._session.delete(f"{_BASE}{path}", json=json, **kwargs)
        _raise_for_status(resp)
        if resp.status_code == 204:
            return {}
        return resp.json()

    # ------------------------------------------------------------------
    # Authentication
    # ------------------------------------------------------------------

    def signin(self, email: str, password: str) -> dict[str, Any]:
        """Sign in with email and password.

        Args:
            email: TimeTree account email address.
            password: Account password.

        Returns:
            Raw signin response dict.

        Raises:
            AuthError: If credentials are incorrect.
        """
        csrf = self._get_csrf_token()
        self._set_csrf(csrf)
        body = {
            "uid": email,
            "password": password,
            "uuid": self._device_uuid,
        }
        resp = self._session.put(f"{_BASE}/api/v1/auth/email/signin", json=body)
        _raise_for_status(resp)
        data = resp.json()
        # Refresh CSRF token from response headers if provided
        new_csrf = resp.headers.get("x-csrf-token")
        if new_csrf:
            self._set_csrf(new_csrf)
        return data

    def get_auth_info(self) -> dict[str, Any]:
        """Get information about registered authentication methods.

        Returns:
            Dict with keys ``email``, ``facebook``, ``apple``.
        """
        return self._get("/api/v1/auths")

    # ------------------------------------------------------------------
    # User
    # ------------------------------------------------------------------

    def get_user(self) -> User:
        """Get the currently authenticated user's profile.

        Returns:
            :class:`~timetree.models.User` instance.
        """
        data = self._get("/api/v1/user")
        return User.from_dict(data["user"])

    def get_user_setting(self) -> UserSetting:
        """Get the authenticated user's settings (language, weekday start, etc.).

        Returns:
            :class:`~timetree.models.UserSetting` instance.
        """
        data = self._get("/api/v1/user/setting")
        return UserSetting.from_dict(data["user_setting"])

    # ------------------------------------------------------------------
    # Calendars
    # ------------------------------------------------------------------

    def get_calendars(self) -> list[Calendar]:
        """Get all calendars the authenticated user belongs to.

        Returns:
            List of :class:`~timetree.models.Calendar` instances.
        """
        data = self._get("/api/v2/calendars")
        return [Calendar.from_dict(c) for c in data.get("calendars", [])]

    def get_calendar_users(self, calendar_id: int) -> list[CalendarUser]:
        """Get members of a calendar.

        Args:
            calendar_id: Numeric calendar ID.

        Returns:
            List of :class:`~timetree.models.CalendarUser` instances.
        """
        data = self._get(f"/api/v2/calendars/{calendar_id}/users")
        return [CalendarUser.from_dict(u) for u in data.get("calendar_users", [])]

    def mark_calendar_read(self, calendar_id: int) -> None:
        """Mark all unread items in a calendar as read.

        Args:
            calendar_id: Numeric calendar ID.
        """
        self._put(f"/api/v1/calendar/{calendar_id}/mark")

    # ------------------------------------------------------------------
    # Events
    # ------------------------------------------------------------------

    def get_events_sync(self, calendar_id: int) -> list[Event]:
        """Full sync — fetch all events in the calendar.

        Args:
            calendar_id: Numeric calendar ID.

        Returns:
            List of :class:`~timetree.models.Event` instances.
        """
        data = self._get(f"/api/v1/calendar/{calendar_id}/events/sync")
        return [Event.from_dict(e) for e in data.get("events", [])]

    def get_events(
        self, calendar_id: int, since: int | None = None
    ) -> tuple[list[Event], int]:
        """Incremental sync — fetch events updated after *since*.

        Args:
            calendar_id: Numeric calendar ID.
            since: Unix millisecond timestamp. Pass the ``since`` value
                   returned by the previous call to fetch only new/updated
                   events.  Omit (or pass ``None``) to fetch all events.

        Returns:
            Tuple of ``(events, next_since)`` where *next_since* should be
            stored and passed as *since* in the next call.
        """
        params: dict[str, Any] = {}
        if since is not None:
            params["since"] = since
        data = self._get(
            f"/api/v1/calendar/{calendar_id}/events", params=params
        )
        events = [Event.from_dict(e) for e in data.get("events", [])]
        next_since: int = data.get("since", since or 0)
        return events, next_since

    def create_event(
        self,
        calendar_id: int,
        title: str,
        start_at: datetime,
        end_at: datetime,
        *,
        all_day: bool = False,
        label_id: int = 1,
        note: str = "",
        location: str = "",
        attendees: list[int] | None = None,
        start_timezone: str = "Asia/Tokyo",
        end_timezone: str = "Asia/Tokyo",
    ) -> Event:
        """Create a new event in a calendar.

        Args:
            calendar_id: Target calendar ID.
            title: Event title.
            start_at: Start time (timezone-aware or naive UTC).
            end_at: End time.
            all_day: Whether the event lasts all day.
            label_id: Color label ID (1–10).
            note: Optional notes / description.
            location: Optional location string.
            attendees: List of user IDs to add as attendees.
            start_timezone: IANA timezone for start time (e.g. ``"Asia/Tokyo"``).
            end_timezone: IANA timezone for end time.

        Returns:
            The created :class:`~timetree.models.Event`.
        """
        def _to_ms(dt: datetime) -> int:
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return int(dt.timestamp() * 1000)

        body: dict[str, Any] = {
            "title": title,
            "all_day": all_day,
            "start_at": _to_ms(start_at),
            "start_timezone": start_timezone,
            "end_at": _to_ms(end_at),
            "end_timezone": end_timezone,
            "label_id": label_id,
            "note": note,
            "location": location,
            "attendees": attendees or [],
            "recurrences": [],
            "alerts": [],
            "attachment": {"virtual_user_attendees": []},
            "category": 1,
        }
        data = self._post(f"/api/v1/calendar/{calendar_id}/event", json=body)
        return Event.from_dict(data["event"])

    def delete_event(self, calendar_id: int, event_id: str) -> None:
        """Delete an event.

        Args:
            calendar_id: Calendar ID the event belongs to.
            event_id: Event UUID string.
        """
        self._delete(f"/api/v1/calendar/{calendar_id}/event/{event_id}")

    def get_event_activities(
        self, calendar_id: int, event_id: str
    ) -> list[dict[str, Any]]:
        """Get activity log (comments, edits) for an event.

        Args:
            calendar_id: Calendar ID.
            event_id: Event UUID string.

        Returns:
            List of raw activity dicts.
        """
        data = self._get(
            f"/api/v1/calendar/{calendar_id}/event/{event_id}/activities"
        )
        return data.get("event_activities", [])

    # ------------------------------------------------------------------
    # Memorial days (public holidays)
    # ------------------------------------------------------------------

    def get_memorial_days(
        self,
        from_date: datetime,
        to_date: datetime,
        countries: list[str] | None = None,
    ) -> list[MemorialDay]:
        """Fetch public holidays / memorial days for a date range.

        Args:
            from_date: Start of range.
            to_date: End of range.
            countries: ISO country codes, e.g. ``["JP"]``. Defaults to ``["JP"]``.

        Returns:
            List of :class:`~timetree.models.MemorialDay` instances.
        """
        if countries is None:
            countries = ["JP"]
        params: dict[str, Any] = {
            "country_iso[]": countries,
            "from": from_date.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "to": to_date.strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        data = self._get("/api/v2/memorialdays", params=params)
        return [MemorialDay.from_dict(d) for d in data.get("memorial_days", [])]
