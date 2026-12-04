# Second Brain (demo copy)

A copy of the second brain Cole runs every day, built the same way, with the personal details swapped for made-up ones so it can be shown on screen. Same folders, same hooks, same skills, same memory rules. The people, clients and messages are invented; the way it works is not.

## What's in it

| | Where |
|---|---|
| **Context**: two LLM wikis, index first | `Memory/` (Cole's work) and `Wiki/` (outside knowledge), both Obsidian vaults in one |
| **Connections**: Gmail, Google Calendar, tasks, Slack | `.claude/scripts/query.py` over `.claude/scripts/connections/` |
| **Capabilities**: skills | `.claude/skills/` - check-in, email-draft, reflect, llm-wiki, memory-lint |
| **Cadence**: hooks and schedules | `.claude/settings.json` hooks; `scheduled_checkin.py`, `scheduled_reflect.py` |

Read `CLAUDE.md` for how memory works (State vs Event, where every fact goes).

## Try it

Open this folder in Claude Code (desktop app Code tab, or `claude` in a terminal) and ask:

- "What's on my plate this week?" - answered from memory the SessionStart hook loads.
- "Run the check-in" - reads inbox, calendar, tasks and Slack; flags clashes; drafts replies.
- "Lint memory" / "Lint the wiki"
- "What does the wiki say about how far an index scales?"

Open the folder as an Obsidian vault to read and fix everything by hand.

## Commands

```bash
python3 .claude/scripts/query.py all                   # what a check-in sees
python3 .claude/scripts/memory_lint.py                 # memory structure
python3 .claude/skills/llm-wiki/scripts/wiki_ops.py lint
python3 .claude/hooks/session_start.py --print         # what every session loads
python3 .claude/scripts/reset_demo.py --apply          # back to the recorded starting point
```

## Connections

`.claude/data/connections.json` (fixture everywhere) plus a gitignored `.claude/data/connections.local.json` on this machine pick a backend per source: `fixture` (the made-up data in `.claude/data/fixtures/`) or `live` (a real Google Calendar or task project, credentials in `.claude/data/secrets/`, which never leaves the machine). A live source that can't be reached, as in a cloud routine, falls back to its fixture.

Requires Python 3.10+. No packages to install.
