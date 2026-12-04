"""Turn a saved stretch of conversation into a short summary in today's daily log.

Started detached by the SessionEnd / PreCompact hooks. Calls Claude Code headless with no
tools: the model only reads the conversation and writes bullets. If nothing is worth
keeping it answers FLUSH_OK and the log records just that.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shared import ROOT, STATE, append_to_daily_log, now  # noqa: E402

PROMPT = """Memory flush. A Claude Code session in Cole's second brain just {event_phrase}.
Today is {today}. That is the only date that matters: never mention a system, environment or session date, and never comment on dates not matching.
Review the conversation below and respond with a concise summary of what is worth remembering.
Do NOT use any tools - just return plain text.

Format your response as bullet points covering:
- Decisions made and their rationale
- Lessons learned or mistakes to avoid
- Important facts, dates or changes discovered (say which note they belong to)
- Action items or follow-ups mentioned
- Key context that would be lost once this session is gone

Skip anything that is:
- Routine tool calls or file reads
- Content that's already in memory files
- Trivial back-and-forth or clarification exchanges
- Remarks about the session itself (what the transcript does or does not show)

Plain bullets, no bold, no em dashes. If nothing is worth saving, respond with exactly: FLUSH_OK

## Conversation

{context}
"""

SECTION = {"SessionEnd": "Session Flush", "PreCompact": "Pre-Compaction Flush"}


def summarize(context: str, event: str) -> str:
    claude = shutil.which("claude") or "claude"
    phrase = "ended" if event == "SessionEnd" else "is about to be compacted"
    today = now().strftime("%A, %B %#d, %Y") if sys.platform == "win32" else now().strftime("%A, %B %-d, %Y")
    prompt = PROMPT.format(event_phrase=phrase, today=today, context=context[-15_000:])
    import os

    env = {**os.environ, "DEMO_SKIP_FLUSH": "1"}  # the flush's own session must not flush
    # Claude Code doesn't pass its login to hooks. FLUSH_ACCOUNT_VAR names an env var holding
    # an OAuth token to use instead (e.g. a second account); otherwise the machine's login is used.
    account_var = os.environ.get("FLUSH_ACCOUNT_VAR")
    if account_var and os.environ.get(account_var):
        env["CLAUDE_CODE_OAUTH_TOKEN"] = os.environ[account_var]
    result = subprocess.run(
        [claude, "-p", "--model", "sonnet", "--tools", "", "--setting-sources", "", "--no-session-persistence"],
        input=prompt,
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(ROOT),
        timeout=240,
        env=env,
    )
    if result.returncode != 0:
        raise RuntimeError((result.stderr or result.stdout or "claude -p failed").strip()[:300])
    return result.stdout.strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--context-file", required=True)
    ap.add_argument("--event", default="SessionEnd")
    args = ap.parse_args()
    ctx_path = Path(args.context_file)
    section = SECTION.get(args.event, "Session Flush")
    try:
        summary = summarize(ctx_path.read_text(encoding="utf-8"), args.event)
        if "FLUSH_OK" in summary:
            append_to_daily_log(section, "FLUSH_OK - Nothing worth saving from this session")
        else:
            append_to_daily_log(section, summary)
        ctx_path.unlink(missing_ok=True)
    except Exception as e:  # keep the context file so it can be retried
        append_to_daily_log(section, f"**ERROR**: Memory flush failed - {e}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
