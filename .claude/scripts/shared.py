"""Paths and small helpers shared by the hooks, skills and scripts.

Standard library only, so every hook runs with a bare `python` on any machine,
including the cloud sessions a routine starts.
"""

from __future__ import annotations

import os
import re
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MEMORY = ROOT / "Memory"
WIKI = ROOT / "Wiki"
ENTITIES = WIKI / "entities"
CONCEPTS = WIKI / "concepts"
DAILY = MEMORY / "daily"
DATA = ROOT / ".claude" / "data"
STATE = DATA / "state"
FIXTURES = DATA / "fixtures"

# Your timezone (IANA name). On Windows, `pip install tzdata` if ZoneInfo can't find it; it falls back to the
# machine's local time.
TZ_NAME = os.environ.get("SECOND_BRAIN_TZ", "America/Chicago")

DAILY_LOG_HEADER = "# Daily Log: {date}\n\n"


def now() -> datetime:
    """Local time. DEMO_NOW pins the clock (the demo sets it in .claude/settings.json so its made-up week
    looks current; delete it there when the brain is yours):
    DEMO_NOW=YYYY-MM-DDTHH:MM pins date and time; DEMO_NOW=YYYY-MM-DD pins only the date
    and keeps the real time of day."""
    try:
        from zoneinfo import ZoneInfo

        real = datetime.now(ZoneInfo(TZ_NAME)).replace(tzinfo=None)
    except Exception:
        real = datetime.now()
    pinned = os.environ.get("DEMO_NOW")
    if pinned:
        if "T" in pinned:
            return datetime.fromisoformat(pinned)
        d = datetime.fromisoformat(pinned)
        return real.replace(year=d.year, month=d.month, day=d.day)
    return real


def today_str() -> str:
    return now().strftime("%Y-%m-%d")


def daily_log_path(day: str | None = None) -> Path:
    return DAILY / f"{day or today_str()}.md"


def append_to_daily_log(section: str, content: str, day: str | None = None) -> Path:
    """Append `### {section} (HH:MM)` + content to the end of the day's log (an event: append-only)."""
    path = daily_log_path(day)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or not path.read_text(encoding="utf-8").strip():
        path.write_text(DAILY_LOG_HEADER.format(date=day or today_str()), encoding="utf-8")
    stamp = now().strftime("%H:%M")
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(f"### {section} ({stamp})\n\n{content.strip()}\n\n")
    return path


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (FileNotFoundError, UnicodeDecodeError):
        return ""


def strip_frontmatter(text: str) -> str:
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            return text[end + 4 :].lstrip("\n")
    return text


def frontmatter(text: str) -> dict[str, str]:
    """Tiny YAML-ish reader: top-level `key: value` pairs only (enough for page metadata)."""
    out: dict[str, str] = {}
    if not text.startswith("---"):
        return out
    end = text.find("\n---", 3)
    if end == -1:
        return out
    for line in text[3:end].splitlines():
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if m:
            out[m.group(1)] = m.group(2).strip()
    return out


def yesterday_str() -> str:
    return (now() - timedelta(days=1)).strftime("%Y-%m-%d")
