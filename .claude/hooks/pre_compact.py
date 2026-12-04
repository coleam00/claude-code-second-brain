"""PreCompact hook: save the conversation to the daily log before Claude Code compacts it."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _flush_common import run  # noqa: E402

if __name__ == "__main__":
    try:
        raise SystemExit(run("PreCompact"))
    except Exception:
        raise SystemExit(0)
