"""Put the vault back to the recorded starting point before a take.

    python3 .claude/scripts/reset_demo.py                  # show what would change
    python3 .claude/scripts/reset_demo.py --apply          # reset this checkout
    python3 .claude/scripts/reset_demo.py --apply --push   # ...and reset GitHub main too (for the routine)

Resets branch `main` to the `demo-baseline` tag: drops commits made during a take, restores
every changed file, deletes new files (drafts, today's log, wiki pages, reviews/, a
weekly-review skill) and clears local state. Keeps the gitignored `connections.local.json` and
secrets, so live connections stay live. Other branches (e.g. `rehearsal`) are untouched.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shared import DATA, ROOT, STATE  # noqa: E402

TAG = "demo-baseline"
KEEP = DATA / "connections.local.json"  # gitignored anyway; belt and braces


def git(*args: str, check: bool = True) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=check).stdout


def main() -> int:
    apply, push = "--apply" in sys.argv, "--push" in sys.argv
    git("rev-parse", TAG)  # fails loudly if the tag is missing
    branch = git("rev-parse", "--abbrev-ref", "HEAD").strip()
    ahead = git("rev-list", "--count", f"{TAG}..HEAD").strip()
    changed = git("diff", "--name-only", TAG).split()
    untracked = git("ls-files", "--others", "--exclude-standard").split()
    print(f"On {branch}: {ahead} commit(s) past {TAG}, {len(changed)} changed file(s), {len(untracked)} new file(s).")
    for f in (changed + untracked)[:40]:
        print(f"  {f}")
    if not apply:
        print("\nDry run. Re-run with --apply to reset (add --push to reset GitHub main as well).")
        return 0
    if branch != "main":
        git("checkout", "-q", "-f", "main")
    keep = KEEP.read_text(encoding="utf-8") if KEEP.exists() else None
    git("reset", "-q", "--hard", TAG)
    git("clean", "-q", "-fd", "--", "Memory", "Wiki", "reviews", ".claude/skills", ".claude/scripts", ".claude/hooks", check=False)
    shutil.rmtree(ROOT / "reviews", ignore_errors=True)
    shutil.rmtree(ROOT / ".claude" / "skills" / "weekly-review", ignore_errors=True)
    shutil.rmtree(STATE, ignore_errors=True)
    if keep is not None:
        KEEP.write_text(keep, encoding="utf-8")
    if push:
        print(git("push", "-f", "origin", "main") or "GitHub main reset to the starting point.")
    print("Reset to the recorded starting point." + ("" if keep is None else " Live connection settings kept."))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
