"""SessionEnd hook: save what happened in this session to today's daily log."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _flush_common import run  # noqa: E402

if __name__ == "__main__":
    try:
        raise SystemExit(run("SessionEnd"))
    except Exception:
        raise SystemExit(0)  # a memory hook must never break the session
