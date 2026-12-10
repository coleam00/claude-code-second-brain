"""Tasks (Asana in this demo; swap this file for Linear, Todoist, Jira and so on).

live:    reads ONE Asana project (project_gid in connections.local.json) through the Asana API,
         with a token in .claude/data/secrets/tasks.json.
fixture: fixtures/tasks.json (the same tasks, made up).

Timing words are strict, exactly like the real heartbeat:
  overdue   = due date strictly before today
  due today = due today. On schedule. Never "late" or "overdue".
  due soon  = due in the next few days
"""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta

from . import backend, fixture, secret, settings
from shared import now

API = "https://app.asana.com/api/1.0"
SOURCE_NOTE = ""


def api(method: str, path: str, params: dict | None = None, body: dict | None = None) -> dict:
    url = f"{API}{path}" + (f"?{urllib.parse.urlencode(params)}" if params else "")
    data = json.dumps({"data": body}).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Authorization": f"Bearer {secret('tasks')['token']}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        raw = r.read()
    return json.loads(raw) if raw else {}


def _live() -> list[dict]:
    project = settings("tasks")["project_gid"]
    res = api("GET", f"/projects/{project}/tasks", {"opt_fields": "name,due_on,completed,notes,memberships.section.name", "limit": 100})
    out = []
    for t in res.get("data", []):
        section = next((m["section"]["name"] for m in t.get("memberships", []) if m.get("section")), "")
        out.append({"id": t["gid"], "name": t["name"], "due": t.get("due_on"), "completed": t.get("completed", False), "area": section, "notes": t.get("notes", "")})
    return out


def all_tasks() -> list[dict]:
    global SOURCE_NOTE
    if backend("tasks") == "live":
        try:
            SOURCE_NOTE = ""
            return _live()
        except Exception as e:
            SOURCE_NOTE = f"(live task list unavailable: {type(e).__name__}; showing the local copy)"
    return fixture("tasks")["tasks"]


def _open() -> list[dict]:
    return [t for t in all_tasks() if not t.get("completed") and t.get("due")]


def _today() -> date:
    return now().date()


def overdue() -> list[dict]:
    return sorted((t for t in _open() if date.fromisoformat(t["due"]) < _today()), key=lambda t: t["due"])


def due_today() -> list[dict]:
    return [t for t in _open() if date.fromisoformat(t["due"]) == _today()]


def due_soon(days: int = 7) -> list[dict]:
    end = _today() + timedelta(days=days)
    return sorted((t for t in _open() if _today() < date.fromisoformat(t["due"]) <= end), key=lambda t: t["due"])


def format_tasks(tasks: list[dict]) -> str:
    if not tasks:
        return "None."
    out = []
    for t in tasks:
        d = date.fromisoformat(t["due"])
        out.append(f"- {t['name']} (due {d:%a %b} {d.day}) | {t.get('area', '')}" + (f"\n  {t['notes']}" if t.get("notes") else ""))
    return "\n".join(out)
