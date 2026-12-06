"""Connections: the one place the second brain reaches outside itself.

Every skill calls these functions, never an API directly:
    gmail.list_unread_email()   gmail.get_thread(id)
    calendar.upcoming_events()  calendar.today_events()
    tasks.overdue() / due_today() / due_soon()
    slack.recent_slack()

Each source runs on a backend set in .claude/data/connections.json:
    "live"     the real service (Google Calendar, the task manager), scoped to a demo
               calendar / project, credentials in .claude/data/secrets/ (gitignored)
    "fixture"  .claude/data/fixtures/<source>.json (made-up data, same shape)
A live source that fails (no network, no credentials, e.g. in a cloud routine) falls back
to its fixture, and the output says so. Swapping in another service is a one-file change.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts"))  # .claude/scripts/shared.py
from shared import DATA, FIXTURES  # noqa: E402

CONFIG = DATA / "connections.json"
LOCAL = DATA / "connections.local.json"  # gitignored: which sources are live on THIS machine
SECRETS = DATA / "secrets"


def _load(path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def settings(source: str) -> dict:
    return {**_load(CONFIG).get(source, {}), **_load(LOCAL).get(source, {})}


def backend(source: str) -> str:
    return settings(source).get("backend", "fixture")


def secret(name: str) -> dict:
    return json.loads((SECRETS / f"{name}.json").read_text(encoding="utf-8"))


def fixture(name: str) -> dict:
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))
