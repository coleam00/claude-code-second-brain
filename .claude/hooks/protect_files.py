"""PreToolUse hook: the files the agent may read but never change.

- Wiki/raw/**  : raw sources are immutable. Wiki pages get rewritten; the source never does.
- Memory/SOUL.md : who the assistant is. Only Cole edits it.
- ## Log sections are append-only, so an Edit that removes an existing Log line is refused.
- The machinery: .claude/settings*.json, .claude/hooks/**, and the credentials in .claude/data/secrets/ and
  connections.local.json. The agent never changes what it runs or what it is allowed to do; Cole edits these by hand.
  (settings.json denies the same paths; this hook is the second lock, and it also covers unattended runs.)

Paths compare case-insensitively (Windows and macOS file systems are), and a payload that can't be parsed is
BLOCKED, not waved through: a guard that fails open is no guard.

Exit code 2 blocks the tool call and the message goes back to the model.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def rel(path_str: str) -> str:
    try:
        p = Path(path_str)
        if not p.is_absolute():
            p = ROOT / p
        return p.resolve().relative_to(ROOT.resolve()).as_posix()
    except Exception:
        return path_str.replace("\\", "/")


def log_lines(text: str) -> list[str]:
    m = re.search(r"^## Log[ \t]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m:
        return []
    return [ln for ln in m.group(1).splitlines() if ln.startswith("- ")]


def main() -> int:
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        # Windows paths sometimes arrive with unescaped backslashes; repair and retry.
        try:
            payload = json.loads(re.sub(r'(?<!\\)\\(?!["\\])', r"\\\\", raw))
        except Exception:
            print("Blocked: protect_files could not read this tool call, so it is refused (fail closed).", file=sys.stderr)
            return 2
    except Exception:
        print("Blocked: protect_files could not read this tool call, so it is refused (fail closed).", file=sys.stderr)
        return 2
    tool = payload.get("tool_name", "")
    inp = payload.get("tool_input", {}) or {}
    target = rel(inp.get("file_path", "") or inp.get("notebook_path", ""))
    if not target:
        return 0
    low = target.casefold()
    machinery = (low in (".claude/settings.json", ".claude/settings.local.json", ".claude/data/connections.local.json")
                 or low.startswith((".claude/hooks/", ".claude/data/secrets/")))
    if machinery:
        print(f"Blocked: {target} is the second brain's own machinery (settings, hooks or credentials). "
              "The agent never edits these; ask Cole to change it by hand.", file=sys.stderr)
        return 2

    if low.startswith("wiki/raw/") and tool in ("Edit", "MultiEdit") or (
        low.startswith("wiki/raw/") and tool == "Write" and (ROOT / target).exists()
    ):
        print(f"Blocked: {target} is a raw source. Raw sources are immutable; update the wiki pages built on it instead.", file=sys.stderr)
        return 2
    if low == "memory/soul.md" and tool in ("Edit", "MultiEdit", "Write", "NotebookEdit"):
        print("Blocked: SOUL.md is edited by Cole only. Propose the change to him instead.", file=sys.stderr)
        return 2

    # ## Log is append-only: an edit may add lines, never drop or rewrite existing ones.
    if tool in ("Edit", "MultiEdit", "Write") and target.endswith(".md") and (ROOT / target).exists():
        before = (ROOT / target).read_text(encoding="utf-8")
        old_log = log_lines(before)
        if not old_log:
            return 0
        if tool == "Write":
            after = inp.get("content", "")
        else:
            after = before
            edits = inp.get("edits") or [{"old_string": inp.get("old_string", ""), "new_string": inp.get("new_string", ""), "replace_all": inp.get("replace_all", False)}]
            for e in edits:
                if e.get("old_string"):
                    after = after.replace(e["old_string"], e.get("new_string", ""), -1 if e.get("replace_all") else 1)
        new_log = log_lines(after)
        missing = [ln for ln in old_log if ln not in new_log]
        if missing:
            print(
                f"Blocked: this edit would change or remove {len(missing)} existing ## Log line(s) in {target}, "
                f"e.g. {missing[0][:120]!r}. The Log is append-only: add a new line instead.",
                file=sys.stderr,
            )
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
