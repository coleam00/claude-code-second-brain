"""Before/after guard for the reflect skill (the real system runs this as a post-run diff).

    python3 .claude/scripts/reflect_guard.py snapshot   # before changing any memory page
    python3 .claude/scripts/reflect_guard.py check      # after: what did the run break?

`check` reports, for every memory page:
  log-mutated    an existing ## Log line was edited or removed (Log is append-only)
  state-drift    a key gained a Log entry but its Current State line didn't move
  duplicate-key / undated-state / similar-keys   the static Current State checks
Exit 1 on any error so the skill fixes it before finishing.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import freshness  # noqa: E402
from shared import MEMORY, ROOT, STATE, now, read  # noqa: E402

SNAP = STATE / "reflect-snapshot.json"


def snapshot() -> int:
    STATE.mkdir(parents=True, exist_ok=True)
    pages = {p.relative_to(ROOT).as_posix(): read(p) for p in freshness.memory_pages(MEMORY)}
    SNAP.write_text(json.dumps(pages), encoding="utf-8")
    print(f"Snapshot of {len(pages)} memory pages saved.")
    return 0


def check() -> int:
    before = json.loads(SNAP.read_text(encoding="utf-8")) if SNAP.exists() else {}
    findings: list[freshness.Finding] = []
    changed = 0
    for p in freshness.memory_pages(MEMORY):
        rel = p.relative_to(ROOT).as_posix()
        after = read(p)
        old = before.get(rel, "")
        if old != after:
            changed += 1
        findings += freshness.check_page(after, rel, now().date())
        if old:
            findings += freshness.check_log_append_only(old, after, rel)
            findings += freshness.check_state_drift(old, after, rel)
    errors = [f for f in findings if f.level == "error"]
    print(f"Reflect guard: {changed} page(s) changed since the snapshot.")
    print("\n".join(str(f) for f in findings) if findings else "No findings: Logs intact, one dated line per key.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd not in ("snapshot", "check"):
        print(__doc__.strip()); raise SystemExit(0 if cmd in ("-h", "--help") else 2)
    raise SystemExit({"snapshot": snapshot, "check": check}[cmd]())
