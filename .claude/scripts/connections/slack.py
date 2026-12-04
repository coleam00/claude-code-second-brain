"""Slack. Demo backend: fixtures/slack.json (made-up team and community messages)."""

from __future__ import annotations

from datetime import datetime, timedelta

from . import fixture
from shared import now


def recent_slack(hours: int = 48) -> list[dict]:
    since, until = now() - timedelta(hours=hours), now()
    msgs = [m for m in fixture("slack")["messages"] if since <= datetime.fromisoformat(m["ts"]) <= until]
    return sorted(msgs, key=lambda m: m["ts"], reverse=True)


def format_messages(msgs: list[dict]) -> str:
    if not msgs:
        return "No new Slack messages."
    out = []
    for m in msgs:
        when = datetime.fromisoformat(m["ts"])
        out.append(f"- #{m['channel']} {m['user']} ({when:%a} {when:%H:%M}): {m['text']}")
    return "\n".join(out)
