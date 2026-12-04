"""Gmail. Demo backend: fixtures/inbox.json (a made-up inbox). Drafts are written to the vault
(Memory/drafts/active/) by the email-draft skill; nothing here ever sends mail."""

from __future__ import annotations

from datetime import datetime, timedelta

from . import fixture
from shared import now


def _messages() -> list[dict]:
    msgs = fixture("inbox")["messages"]
    cutoff = now()
    return sorted(
        (m for m in msgs if datetime.fromisoformat(m["date"]) <= cutoff),
        key=lambda m: m["date"],
        reverse=True,
    )


def list_unread_email(hours: int = 72) -> list[dict]:
    since = now() - timedelta(hours=hours)
    return [m for m in _messages() if m.get("unread") and datetime.fromisoformat(m["date"]) >= since]


def unread_count() -> int:
    return sum(1 for m in _messages() if m.get("unread"))


def get_thread(thread_id: str) -> list[dict]:
    return sorted((m for m in _messages() if m["thread_id"] == thread_id), key=lambda m: m["date"])


def format_emails(msgs: list[dict]) -> str:
    if not msgs:
        return "No unread email."
    out = []
    for m in msgs:
        when = datetime.fromisoformat(m["date"])
        out.append(
            f"- **{m['subject']}** from {m['from']} ({when:%a %b} {when.day}, {when:%H:%M}) [thread_id: {m['thread_id']}]\n"
            f"  {m['snippet']}"
        )
    return "\n".join(out)


def format_thread(msgs: list[dict]) -> str:
    out = []
    for m in msgs:
        when = datetime.fromisoformat(m["date"])
        out.append(f"### {m['from']} - {when:%a %b} {when.day}, {when:%H:%M}\nSubject: {m['subject']}\n\n{m['body'].strip()}\n")
    return "\n".join(out) if out else "Thread not found."
