"""Nightly reflection. Runs the reflect skill headless over yesterday's daily log.

    0 5 * * *  cd /path/to/second-brain && python3 .claude/scripts/scheduled_reflect.py
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shared import ROOT, yesterday_str  # noqa: E402


def main() -> int:
    day = sys.argv[1] if len(sys.argv) > 1 else yesterday_str()
    prompt = (
        f"Run the reflect skill over the daily log for {day}. This is the scheduled nightly run: "
        "nobody is watching, so don't ask questions. Finish with reflect_guard check and memory lint clean."
    )
    claude = shutil.which("claude") or "claude"
    result = subprocess.run(
        [claude, "-p", prompt, "--permission-mode", "acceptEdits",
         "--allowedTools", "Read,Glob,Grep,Edit,Write,Bash(python3 .claude/scripts/*),Bash(python3 .claude/skills/*),Bash(python .claude/scripts/*),Bash(python .claude/skills/*)"],
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8",
        env={**os.environ, "SECOND_BRAIN_NO_FLUSH": "1"},  # the run logs itself; no extra session summary
        timeout=1800,
    )
    sys.stdout.reconfigure(encoding="utf-8")
    print(result.stdout.strip() or result.stderr.strip())
    return result.returncode


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip()); raise SystemExit(0)
    raise SystemExit(main())
