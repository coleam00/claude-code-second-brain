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

# Unattended, so least privilege (security review 2026-12-11): it may write notes (Memory/, Wiki/) and run only the
# scripts this job needs. dontAsk denies anything else instead of prompting. Never acceptEdits here: that mode
# approves edits to ANY file, code and settings included, while the run is reading outside data (calendar, tasks).
ALLOWED = ",".join(['Read', 'Glob', 'Grep', 'Edit(Memory/**)', 'Write(Memory/**)', 'Edit(Wiki/**)', 'Write(Wiki/**)', 'Bash(python3 .claude/skills/integrations/scripts/query.py *)', 'Bash(python3 .claude/scripts/daily_log.py *)', 'Bash(python3 .claude/scripts/check_draft.py *)', 'Bash(python .claude/skills/integrations/scripts/query.py *)', 'Bash(python .claude/scripts/daily_log.py *)', 'Bash(python .claude/scripts/check_draft.py *)'])
DENIED = "Read(.claude/data/secrets/**),Read(.claude/data/connections.local.json),Edit(.claude/**),Write(.claude/**),WebFetch,WebSearch"


def main() -> int:
    claude = shutil.which("claude") or "claude"
    result = subprocess.run(
        [claude, "-p", PROMPT, "--permission-mode", "dontAsk", "--allowedTools", ALLOWED, "--disallowedTools", DENIED],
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
