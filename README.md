# Demo Second Brain

The second brain I run my business on, built entirely on Claude Code, rebuilt with made-up people and clients so you
can see every piece of it, try it yourself, and build your own. Same folders, hooks, skills and memory rules as my
real one; only the data is invented.

It's a Claude Code project: one folder of markdown (an [Obsidian](https://obsidian.md) vault, optional) plus some
hooks, skills and small Python scripts under `.claude/`. No app, no database, nothing to install beyond Python.

## What's inside

| | What it does | Where |
|---|---|---|
| **Context** | The memory: an [LLM wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) of people, clients, projects and ideas, plus a memory layer for what's true right now, daily logs and drafts | `Wiki/`, `Memory/` |
| **Connections** | Email, calendar, tasks and Slack through one small command line (made-up data out of the box) | `.claude/skills/integrations/` |
| **Capabilities** | Skills: check-in, email drafts, reflect, wiki, memory lint, weekly review | `.claude/skills/` |
| **Cadence** | Hooks load memory into every session and save what happened at the end; skills run on a schedule | `.claude/settings.json`, `.claude/hooks/`, `.claude/scripts/` |

Two ideas do most of the work:
- **Index first.** Every session starts with the indexes loaded (`Memory/MEMORY.md`, `Wiki/index.md`), so the agent
  follows one link to the page it needs instead of searching everything.
- **Current State and Log.** Every page keeps one dated line per thing that changes (replaced when it changes,
  the old line moved to the Log) and an append-only Log of what happened. That's what keeps it from answering with
  stale facts.

`CLAUDE.md` has the full rules and folder map.

## Try it (about 2 minutes)

You need [Claude Code](https://code.claude.com) (terminal or the desktop app) and Python 3.10 or newer.

```bash
git clone https://github.com/coleam00/demo-second-brain.git
cd demo-second-brain
claude
```

Trust the folder when asked (that's what lets the hooks load the memory). Then try:

- "Who's Priya and what does she need from me?" (answered from the memory the SessionStart hook loads)
- "Run the check-in" (reads the inbox, calendar, tasks and Slack, flags conflicts, drafts replies)
- `/weekly-review` (the skill I built live in the video: one HTML page of what changed, what's stale, what clashes)
- "What does the wiki say about how far an index scales?"
- "Lint memory" (checks structure: links, index entries, one dated line per key; stale facts are what the check-in,
  reflect and the weekly review catch)

Good to know:
- **The demo lives on Sun Dec 6, 2026,** the day the video was recorded. `DEMO_NOW` in `.claude/settings.json` pins
  the date so the made-up week looks current whenever you open it. Delete that line when the brain is yours.
- **A few problems are planted on purpose** for the check-in and the weekly review to find: the Northwind workshop
  moved but its Current State line still has the old dates, two commitments clash on Tue 12/8, a replay that was
  due 12/4 was never posted, and a new wiki source contradicts an older page.
- **Running it headless (`claude -p`) or on a timer:** the project's permission list only applies once you've trusted
  the folder in an interactive session (or pass `--allowedTools`, as `.claude/scripts/scheduled_*.py` do).
- **Every session that ends saves a summary** to today's daily log with a short background `claude -p` call on your
  account. Set `SECOND_BRAIN_NO_FLUSH=1` to turn that off.
- Open the folder as a vault in Obsidian to read and edit everything by hand.

## Build your own

**Let it plan yours.** In this folder, ask Claude Code:

> Use the create-second-brain-prd skill to plan my own second brain.

It interviews you (or reads a filled-out `.claude/skills/create-second-brain-prd/my-second-brain-requirements.md`),
then writes a phased build plan for a new folder: the LLM wiki and memory layer first, then hooks, your
integrations, your skills, and the schedules, each phase pointing at the files here that already do that job. Then
say "build phase 1" and keep going.

**Or make this one yours.** Fill in `Memory/USER.md` (you, your work, your tone) and `Memory/SOUL.md` (how it
should behave), clear out the made-up pages in `Wiki/` and `Memory/`, delete `DEMO_NOW` and add `"SECOND_BRAIN_TZ": "<your IANA timezone>"` in the `env` block of
`.claude/settings.json`, swap "Cole" for your name (`grep -rl Cole CLAUDE.md .claude` lists the files: CLAUDE.md,
the skills and a few scripts, including the email sign-off in `check_draft.py`), and connect your accounts (see "Going live" in `.claude/skills/integrations/SKILL.md`).

**Run it on a schedule.** Push your vault to a private GitHub repo and create a routine (desktop app: Code tab,
Scheduled, New task, pick the cloud; or `/schedule` in the terminal) with a prompt like "Run the weekly-review skill,
add a line to today's daily log saying what it found, then commit and push it all to main." It runs even when your
computer is off. For jobs that need your local credentials, `.claude/scripts/scheduled_checkin.py` and
`scheduled_reflect.py` run a skill headless from cron, launchd or Task Scheduler.

## Commands

Run from the repo root (`python3` or `python`):

```bash
python3 .claude/skills/integrations/scripts/query.py all     # everything a check-in sees
python3 .claude/scripts/memory_lint.py                       # health check of the whole brain
python3 .claude/skills/llm-wiki/scripts/wiki_ops.py lint     # wiki structure check
python3 .claude/hooks/session_start.py --print               # exactly what every session loads
```

## License

MIT
