"""Example: Sign in and list all calendars and their members.

Set environment variables before running:
    TIMETREE_EMAIL=you@example.com
    TIMETREE_PASSWORD=yourpassword
"""
import os
import sys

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
print(f"Found {len(calendars)} calendar(s).\n")

for cal in calendars:
    print(f"  [{cal.id}] {cal.name}  (purpose={cal.purpose})")
    members = client.get_calendar_users(cal.id)
    for m in members:
        print(f"    - {m.name} (user_id={m.user_id}, role={m.role})")
    print()
