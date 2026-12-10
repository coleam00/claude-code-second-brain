"""Shared by the SessionEnd and PreCompact hooks.

Both do the same cheap thing inside the hook (a hook must return fast): read the session
transcript, keep the last stretch of real conversation, save it to a context file, and hand
it to memory_flush.py in a detached process. The model call happens there, after the
session is gone, so closing a session never waits on it.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STATE = ROOT / ".claude" / "data" / "state"
SCRIPTS = ROOT / ".claude" / "scripts"

MAX_TURNS = 30
MAX_CONTEXT_CHARS = 15_000
MIN_TURNS_TO_FLUSH = 2  # one real exchange; the summarizer answers FLUSH_OK when nothing is worth keeping


def read_payload() -> dict:
    raw = sys.stdin.read()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Windows paths sometimes arrive with unescaped backslashes.
        import re

        return json.loads(re.sub(r'(?<!\\)\\(?!["\\])', r"\\\\", raw))


def _text_of(content) -> str:
    if isinstance(content, str):
        return content
    parts = []
    for block in content or []:
        if isinstance(block, dict) and block.get("type") == "text":
            parts.append(block.get("text", ""))
    return "\n".join(p for p in parts if p)


def extract_conversation(transcript_path: str) -> tuple[str, int]:
    """User and assistant TEXT only (tool calls and results are noise for a summary)."""
    turns: list[str] = []
    path = Path(transcript_path)
    if not path.exists():
        return "", 0
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        msg = entry.get("message") if isinstance(entry.get("message"), dict) else entry
        role = msg.get("role") or entry.get("type")
        if role not in ("user", "assistant"):
            continue
        text = _text_of(msg.get("content")).strip()
        if not text or text.startswith("<") and "hook" in text[:200].lower():
            continue
        turns.append(f"**{'User' if role == 'user' else 'Assistant'}:** {text}\n")
    turns = turns[-MAX_TURNS:]
    context = "\n".join(turns)
    if len(context) > MAX_CONTEXT_CHARS:
        context = context[-MAX_CONTEXT_CHARS:]
        boundary = context.find("\n**")
        if boundary != -1:
            context = context[boundary + 1 :]
    return context, len(turns)


def spawn_detached(args: list[str]) -> None:
    kwargs: dict = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True)
    if os.name == "nt":
        flags = subprocess.CREATE_NEW_PROCESS_GROUP | 0x00000010 | 0x01000000  # NEW_CONSOLE | BREAKAWAY_FROM_JOB
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = 0
        try:
            subprocess.Popen(args, creationflags=flags, startupinfo=si, **kwargs)
            return
        except OSError:
            subprocess.Popen(args, creationflags=flags & ~0x01000000, startupinfo=si, **kwargs)
            return
    subprocess.Popen(args, start_new_session=True, **kwargs)


def run(event: str) -> int:
    if os.environ.get("CLAUDE_CODE_REMOTE") or os.environ.get("SECOND_BRAIN_NO_FLUSH"):
        return 0  # cloud sessions (routines) have nobody to flush for, and no machine to keep it on
    try:
        payload = read_payload()
    except Exception:
        return 0
    context, turns = extract_conversation(payload.get("transcript_path", ""))
    min_turns = MIN_TURNS_TO_FLUSH if event == "SessionEnd" else 1
    if turns < min_turns or not context.strip():
        return 0
    STATE.mkdir(parents=True, exist_ok=True)
    session = payload.get("session_id", "unknown")
    ctx = STATE / f"flush-{event}-{session}-{datetime.now():%Y%m%d-%H%M%S}.md"
    ctx.write_text(context, encoding="utf-8")
    spawn_detached([sys.executable, str(SCRIPTS / "memory_flush.py"), "--context-file", str(ctx), "--event", event])
    return 0
