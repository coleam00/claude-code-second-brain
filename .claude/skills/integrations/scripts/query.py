"""One command line over every connection. Skills call this; it prints plain text.

    python3 .claude/skills/integrations/scripts/query.py gmail unread [--hours 72]
    python3 .claude/skills/integrations/scripts/query.py gmail thread <thread_id>
    python3 .claude/skills/integrations/scripts/query.py calendar today
    python3 .claude/skills/integrations/scripts/query.py calendar upcoming [--days 7]
    python3 .claude/skills/integrations/scripts/query.py tasks [overdue|today|soon] [--days 7]
    python3 .claude/skills/integrations/scripts/query.py slack recent [--hours 48]
    python3 .claude/skills/integrations/scripts/query.py all          # everything a check-in needs, one call
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))  # shared.py
from connections import calendar, gmail, slack, tasks  # noqa: E402
from shared import now  # noqa: E402


def everything() -> str:
    t = now()
    parts = [
        f"# Check-in data ({t:%A %b} {t.day}, {t:%H:%M})",
        f"## Email (Gmail)\nUnread in the last 72 hours: {len(gmail.list_unread_email(72))}\n{gmail.format_emails(gmail.list_unread_email(72))}",
        f"## Calendar (Google Calendar, today + next 7 days)\n{calendar.format_events(calendar.upcoming_events(7))}",
        "## Tasks\n"
        f"### Overdue (due date already passed)\n{tasks.format_tasks(tasks.overdue())}\n"
        f"### Due today (on schedule, NOT overdue)\n{tasks.format_tasks(tasks.due_today())}\n"
        f"### Due in the next 7 days\n{tasks.format_tasks(tasks.due_soon(7))}"
        + (f"\n{tasks.SOURCE_NOTE}" if tasks.SOURCE_NOTE else ""),
        f"## Slack (last 48 hours)\n{slack.format_messages(slack.recent_slack(48))}",
    ]
    return "\n\n".join(parts)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", choices=["gmail", "calendar", "tasks", "slack", "all"])
    ap.add_argument("action", nargs="?", default="")
    ap.add_argument("arg", nargs="?", default="")
    ap.add_argument("--hours", type=int, default=72)
    ap.add_argument("--days", type=int, default=7)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    if a.source == "all":
        print(everything())
    elif a.source == "gmail":
        if a.action == "thread":
            print(gmail.format_thread(gmail.get_thread(a.arg)))
        else:
            print(gmail.format_emails(gmail.list_unread_email(a.hours)))
    elif a.source == "calendar":
        print(calendar.format_events(calendar.today_events() if a.action == "today" else calendar.upcoming_events(a.days)))  # includes the fallback note
    elif a.source == "tasks":
        pick = {"overdue": tasks.overdue, "today": tasks.due_today, "soon": lambda: tasks.due_soon(a.days)}
        if a.action in pick:
            print(tasks.format_tasks(pick[a.action]()))
        else:
            print(f"Overdue:\n{tasks.format_tasks(tasks.overdue())}\n\nDue today:\n{tasks.format_tasks(tasks.due_today())}\n\nDue soon:\n{tasks.format_tasks(tasks.due_soon(a.days))}")
        if tasks.SOURCE_NOTE:
            print(tasks.SOURCE_NOTE)
    elif a.source == "slack":
        print(slack.format_messages(slack.recent_slack(a.hours)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
