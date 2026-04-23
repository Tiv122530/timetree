"""Example: Create an event on the first calendar, then delete it.

Set environment variables before running:
    TIMETREE_EMAIL=you@example.com
    TIMETREE_PASSWORD=yourpassword
"""
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from timetree import AuthError, TimeTreeClient

email = os.environ.get("TIMETREE_EMAIL")
password = os.environ.get("TIMETREE_PASSWORD")

if not email or not password:
    print("Error: set TIMETREE_EMAIL and TIMETREE_PASSWORD environment variables.")
    sys.exit(1)

client = TimeTreeClient()

try:
    client.signin(email, password)
except AuthError as e:
    print(f"Login failed: {e}")
    sys.exit(1)

calendars = client.get_calendars()
if not calendars:
    print("No calendars found.")
    sys.exit(1)

cal = calendars[0]
print(f"Using calendar: {cal.name} (id={cal.id})")

# --- Create event ---
start = datetime(2026, 5, 1, 10, 0, 0, tzinfo=timezone.utc)
end = datetime(2026, 5, 1, 11, 0, 0, tzinfo=timezone.utc)

event = client.create_event(
    calendar_id=cal.id,
    title="Test event from timetree-python",
    start_at=start,
    end_at=end,
    note="Created by the unofficial Python client.",
    location="Tokyo",
)
print(f"Event created: id={event.id}, title={event.title!r}")
print(f"  start={event.start_at}, end={event.end_at}")

# --- Delete event ---
client.delete_event(cal.id, event.id)
print(f"Event {event.id!r} deleted.")
