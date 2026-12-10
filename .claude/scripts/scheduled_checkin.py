"""The check-in, on a timer. Runs the check-in skill headless in this repo.

Scheduled every 30 minutes during working hours (Task Scheduler on Windows, cron elsewhere):
    */30 8-18 * * 1-6  cd /path/to/second-brain && python3 .claude/scripts/scheduled_checkin.py

The session gets the same memory every interactive session gets (the SessionStart hook),
follows the same skill, writes to the same daily log, and drafts into the same folder.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shared import ROOT  # noqa: E402

PROMPT = (
    "Run the check-in skill. This is a SCHEDULED check-in: nobody is watching, so don't ask "
    "questions. If nothing is new since the last check-in in today's log, log CHECKIN_OK and stop."
)


def main() -> int:
    claude = shutil.which("claude") or "claude"
    result = subprocess.run(
        [claude, "-p", PROMPT, "--permission-mode", "acceptEdits",
         "--allowedTools", "Read,Glob,Grep,Edit,Write,Bash(python3 .claude/scripts/*),Bash(python3 .claude/skills/*),Bash(python .claude/scripts/*),Bash(python .claude/skills/*)"],
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8",
        env={**os.environ, "SECOND_BRAIN_NO_FLUSH": "1"},  # the run logs itself; no extra session summary
        timeout=900,
    )
    sys.stdout.reconfigure(encoding="utf-8")
    print(result.stdout.strip() or result.stderr.strip())
    return result.returncode


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip()); raise SystemExit(0)
    raise SystemExit(main())
