"""Example: Sign in and print authenticated user information.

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

user = client.get_user()
print(f"Logged in as: {user.name} (id={user.id})")

setting = client.get_user_setting()
print(f"Language: {setting.lang}, Military time: {setting.military_time}")

auth_info = client.get_auth_info()
print(f"Auth methods: {list(auth_info.get('auths', {}).keys())}")
