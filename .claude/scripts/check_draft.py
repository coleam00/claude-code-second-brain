"""Check a draft against the testable email rules before Cole sees it.

    python3 .claude/scripts/check_draft.py Memory/drafts/active/<file>.md

Checks the `## Draft Reply` section: no em dashes, no markdown, 120 words at most,
opens with "Hi <name>," and closes with "Thanks,\\nCole". Exit 1 on any failure,
so the drafting skill fixes the draft before it's done.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

BANNED = ["circle back", "touch base", "reach out", "sync up", "loop in", "leverage", "bandwidth", "going forward", "hop on a quick call", "i hope this message finds you well", "land well", "landed on", "earns its keep", "reached for", "having a moment"]


def body_of(text: str) -> str:
    m = re.search(r"^## Draft Reply[ \t]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1).strip() if m else ""


def check(path: Path) -> list[str]:
    body = body_of(path.read_text(encoding="utf-8"))
    if not body:
        return ["no '## Draft Reply' section"]
    problems = []
    if chr(0x2014) in body or chr(0x2013) in body:
        problems.append("contains an em/en dash (rule 1)")
    if re.search(r"\*\*[^*\n]+\*\*|^#+\s|^\s*[-*]\s", body, re.M):
        problems.append("contains markdown: bold, a header or bullets (rule 2)")
    words = len(re.findall(r"\b[\w'/.-]+\b", body))
    if words > 120:
        problems.append(f"{words} words; the ceiling is 120, aim for 60 (rule 3)")
    if not re.match(r"^Hi [A-Z][\w-]*( (and|&) [A-Z][\w-]*)?( [A-Z][\w-]*)?,", body):
        problems.append('does not open with "Hi <first name>," (rule 5)')
    if not re.search(r"Thanks,\s*\nCole\s*$", body):
        problems.append('does not close with "Thanks," then "Cole" (rule 5)')
    low = body.lower()
    problems += [f'banned phrase "{p}" (SOUL.md)' for p in BANNED if p in low]
    if re.search(r"\blands\b", low):
        problems.append('banned word "lands" (SOUL.md)')
    return problems


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip()); raise SystemExit(0)
    failed = 0
    for arg in sys.argv[1:]:
        probs = check(Path(arg))
        if probs:
            failed += 1
            print(f"FAIL {arg}")
            print("\n".join(f"  - {p}" for p in probs))
        else:
            words = len(re.findall(r"\b[\w'/.-]+\b", body_of(Path(arg).read_text(encoding='utf-8'))))
            print(f"PASS {arg} ({words} words)")
    raise SystemExit(1 if failed else 0)
