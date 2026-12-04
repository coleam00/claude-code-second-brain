"""Append an entry to today's daily log (an event: append-only).

    python3 .claude/scripts/daily_log.py "Check-in" < note.md
    python3 .claude/scripts/daily_log.py "Check-in" --text "- one line"

Writes `### <section> (HH:MM)` and the text at the end of Memory/daily/YYYY-MM-DD.md,
creating the day's file with its standard header if needed.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shared import ROOT, append_to_daily_log  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("section")
    ap.add_argument("--text")
    a = ap.parse_args()
    sys.stdin.reconfigure(encoding="utf-8")
    body = a.text if a.text is not None else sys.stdin.read()
    if not body.strip():
        raise SystemExit("nothing to log")
    path = append_to_daily_log(a.section, body.replace(chr(0x2014), "-").replace(chr(0x2013), "-"))  # no long dashes in the vault
    print(f"Logged '{a.section}' to {path.relative_to(ROOT).as_posix()}")
