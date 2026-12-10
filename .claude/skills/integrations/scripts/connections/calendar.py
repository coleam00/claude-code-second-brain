"""Google Calendar.

live:    reads ONE calendar (`calendar_id` in .claude/data/connections.local.json) through the Google
         Calendar API, with an OAuth token in .claude/data/secrets/google_token.json.
fixture: fixtures/calendar.json (the same events, made up).
"""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

from . import SECRETS, backend, fixture, settings
from shared import TZ_NAME, now

API = "https://www.googleapis.com/calendar/v3"


def _access_token() -> str:
    path = SECRETS / "google_token.json"
    tok = json.loads(path.read_text(encoding="utf-8"))
    expiry = tok.get("expiry")
    if tok.get("token") and expiry and datetime.fromisoformat(expiry.replace("Z", "")) > datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(minutes=2):
        return tok["token"]
    body = urllib.parse.urlencode({
        "client_id": tok["client_id"], "client_secret": tok["client_secret"],
        "refresh_token": tok["refresh_token"], "grant_type": "refresh_token",
    }).encode()
    with urllib.request.urlopen(urllib.request.Request(tok.get("token_uri", "https://oauth2.googleapis.com/token"), data=body), timeout=15) as r:
        fresh = json.loads(r.read())
    tok["token"] = fresh["access_token"]
    tok["expiry"] = (datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(seconds=fresh.get("expires_in", 3600))).isoformat()
    path.write_text(json.dumps(tok, indent=2), encoding="utf-8")
    return tok["token"]


def api(method: str, path: str, params: dict | None = None, body: dict | None = None) -> dict:
    url = f"{API}{path}" + (f"?{urllib.parse.urlencode(params)}" if params else "")
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Authorization": f"Bearer {_access_token()}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        raw = r.read()
    return json.loads(raw) if raw else {}


def _rfc3339(t: datetime) -> str:
    try:
        from zoneinfo import ZoneInfo
        return t.replace(tzinfo=ZoneInfo(TZ_NAME)).isoformat()
    except Exception:
        return t.astimezone().isoformat()  # the machine's local offset


def _live(start: datetime, end: datetime) -> list[dict]:
    cal = settings("calendar")["calendar_id"]
    res = api("GET", f"/calendars/{urllib.parse.quote(cal)}/events", {
        "timeMin": _rfc3339(start), "timeMax": _rfc3339(end),
        "singleEvents": "true", "orderBy": "startTime", "timeZone": TZ_NAME, "maxResults": 100,
    })
    events = []
    for e in res.get("items", []):
        s, t = e["start"].get("dateTime", e["start"].get("date")), e["end"].get("dateTime", e["end"].get("date"))
        events.append({
            "id": e["id"], "summary": e.get("summary", "(no title)"),
            "start": s[:16], "end": t[:16], "all_day": "dateTime" not in e["start"],
            "location": e.get("location", ""), "description": e.get("description", ""),
        })
    return events


def _fixture(start: datetime, end: datetime) -> list[dict]:
    out = []
    for e in fixture("calendar")["events"]:
        s = datetime.fromisoformat(e["start"])
        if start <= s < end:
            out.append({**e, "all_day": e.get("all_day", False)})
    return sorted(out, key=lambda e: e["start"])


SOURCE_NOTE = ""


def events_between(start: datetime, end: datetime) -> list[dict]:
    global SOURCE_NOTE
    if backend("calendar") == "live":
        try:
            SOURCE_NOTE = ""
            return _live(start, end)
        except Exception as e:  # offline, no token, or a cloud routine
            SOURCE_NOTE = f"(live calendar unavailable: {type(e).__name__}; showing the local copy)"
    return _fixture(start, end)


def today_events() -> list[dict]:
    t = now().replace(hour=0, minute=0, second=0, microsecond=0)
    return events_between(t, t + timedelta(days=1))


def upcoming_events(days: int = 7) -> list[dict]:
    t = now().replace(hour=0, minute=0, second=0, microsecond=0)
    return events_between(t, t + timedelta(days=days + 1))


def format_events(events: list[dict]) -> str:
    if not events:
        return "No events." + (f" {SOURCE_NOTE}" if SOURCE_NOTE else "")
    out, day = [], None
    for e in events:
        s = datetime.fromisoformat(e["start"])
        if s.date() != day:
            day = s.date()
            out.append(f"\n**{s:%A %b} {s.day}**")
        if e.get("all_day"):
            out.append(f"- {e['summary']} (all day)")
        else:
            en = datetime.fromisoformat(e["end"])
            out.append(f"- {s:%H:%M}-{en:%H:%M} {e['summary']}" + (f" | {e['location']}" if e.get("location") else ""))
    if SOURCE_NOTE:
        out.append(SOURCE_NOTE)
    return "\n".join(out).strip()
