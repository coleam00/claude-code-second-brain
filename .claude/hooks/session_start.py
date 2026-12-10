"""SessionStart hook: load the second brain into every new session.

Whatever this returns as `additionalContext` is in the model's context before the first
message, so a fresh session already knows who it is, who Cole is, what is live right now,
and what happened today. Nothing gets pasted in by hand.

Claude Code inlines at most 10,000 characters of one hook's output; anything longer is
saved to a file and the model only sees a short preview. So the context is loaded in
PARTS, one hook call each (see .claude/settings.json), every part kept under PART_BUDGET:

  part 1  Today, Soul, Long-Term Memory: Current State   (never trimmed)
  part 2  User, Core Memories                             (User shaves if needed)
  part 3  the rest of the MEMORY.md index, Repositories   (index shaves first)
  part 4  Wiki index, Recent Daily Log                    (newest lines kept)

Usage:  session_start.py --part N      (what a hook runs)
        session_start.py --print       (all parts, exactly as a session receives them)
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from shared import is_pinned, DAILY, MEMORY, WIKI, daily_log_path, now, read, strip_frontmatter  # noqa: E402

PART_BUDGET = 9_000          # under Claude Code's 10,000-char inline limit, with headroom
MAX_DAILY_LOG_LINES = 40
MAX_DAILY_LOG_CHARS = 5_000
MIN_SECTION_CHARS = 1_500
SEPARATOR = "\n\n---\n\n"
TRUNCATION_MARKER = "\n\n_[truncated to fit the session context budget]_"

# Machine chatter that would crowd the day's decisions out of the log tail.
BOILERPLATE = re.compile(
    r"^\s*(#{1,6}\s*)?(CHECKIN_OK|FLUSH_OK|REFLECTION_OK)\b|^\s*Guardrail:\s",
    re.IGNORECASE,
)


def split_current_state(memory: str) -> tuple[str, str]:
    """Return (the whole `## Current State` block, the rest of the index)."""
    m = re.search(r"^## Current State[ \t]*\n(.*?)(?=^## |\Z)", memory, re.S | re.M)
    if not m:
        return "", memory
    rest = memory[: m.start()] + memory[m.end() :]
    return m.group(1).strip(), rest.strip()


def strip_boilerplate(text: str) -> str:
    lines = [ln for ln in text.splitlines() if not BOILERPLATE.search(ln)]
    out = re.sub(r"\n{3,}", "\n\n", "\n".join(lines))
    return out.lstrip("\n")


def tail_within_budget(text: str) -> str:
    lines = text.splitlines()[-MAX_DAILY_LOG_LINES:]
    while lines and sum(len(ln) + 1 for ln in lines) > MAX_DAILY_LOG_CHARS:
        lines.pop(0)
    return "\n".join(lines)


def recent_daily_log() -> str:
    """Today's log; when it's thin, the newest earlier log first (yesterday, or Friday on a Monday)."""
    today = daily_log_path()
    body = strip_boilerplate(read(today)).strip()
    if body and len(body.splitlines()) > 8:
        return tail_within_budget(body)
    earlier = sorted(p for p in DAILY.glob("*.md") if p.stem < today.stem)
    if not earlier:
        return tail_within_budget(body)
    prev = earlier[-1]
    combined = f"(Most recent earlier log, {prev.stem})\n{tail_within_budget(strip_boilerplate(read(prev)))}"
    if body:
        combined += f"\n\n(Today's log, {today.stem})\n{body}"
    return tail_within_budget(combined) if len(combined) > MAX_DAILY_LOG_CHARS + 200 else combined


def render(sections: list[dict]) -> str:
    return SEPARATOR.join(f"## {s['label']}\n{s['body']}" for s in sections if s["body"])


def shrink_to_budget(sections: list[dict], budget: int) -> None:
    shrinkable = sorted((s for s in sections if s["priority"] and s["body"]), key=lambda s: (-s["priority"], -len(s["body"])))
    for s in shrinkable:
        overflow = len(render(sections)) - budget
        if overflow <= 0:
            return
        keep = max(len(s["body"]) - overflow - len(TRUNCATION_MARKER), MIN_SECTION_CHARS)
        if keep >= len(s["body"]):
            continue
        cut = s["body"][:keep]
        cut = cut[: cut.rfind("\n")] if "\n" in cut else cut
        s["body"] = cut + TRUNCATION_MARKER


def parts() -> dict[int, list[dict]]:
    t = now()
    current_state, rest_of_index = split_current_state(read(MEMORY / "MEMORY.md"))
    return {
        1: [
            {"label": "Today", "body": f"{t:%A}, {t:%B} {t.day}, {t.year} ({t:%H:%M}). Cole's second brain context loads in 4 parts; this is part 1."
             + (f" THIS IS A DEMO FROZEN ON {t:%A} {t:%B} {t.day}, {t.year}: that is today for every answer, note and log line."
                " The date in Claude Code's own environment/system prompt is the real-world date and does NOT apply here."
                " Never run `date` or `Get-Date`, and never call anything late, overdue or past because of the real date." if is_pinned() else ""),
             "priority": 0},
            {"label": "Soul", "body": strip_frontmatter(read(MEMORY / "SOUL.md")).strip(), "priority": 0},
            {"label": "Long-Term Memory: Current State", "body": current_state, "priority": 0},
        ],
        2: [
            {"label": "User", "body": strip_frontmatter(read(MEMORY / "USER.md")).strip(), "priority": 1},
            {"label": "Core Memories", "body": strip_frontmatter(read(MEMORY / "core-memories.md")).strip(), "priority": 0},
        ],
        3: [
            {"label": "Long-Term Memory (index)", "body": rest_of_index, "priority": 3},
            {"label": "Repositories", "body": strip_frontmatter(read(MEMORY / "REPOSITORIES.md")).strip(), "priority": 2},
        ],
        4: [
            {"label": "Wiki Index", "body": strip_frontmatter(read(WIKI / "index.md")).strip(), "priority": 2},
            {"label": "Recent Daily Log", "body": recent_daily_log(), "priority": 1},
        ],
    }


def build_part(n: int) -> str:
    sections = parts()[n]
    shrink_to_budget(sections, PART_BUDGET)
    return render(sections)


def main(n: int) -> int:
    try:
        sys.stdin.read()  # the hook payload; nothing in it changes what we load
    except Exception:
        pass
    context = build_part(n)
    if not context:
        return 0
    out = {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": context}}
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stdout.write(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--print" in sys.argv:  # debugging: show exactly what a session receives
        for n in parts():
            text = build_part(n)
            print(f"===== part {n}: {len(text)} chars =====\n{text}\n")
        raise SystemExit(0)
    part = int(sys.argv[sys.argv.index("--part") + 1]) if "--part" in sys.argv else 1
    raise SystemExit(main(part))
