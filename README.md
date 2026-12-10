<p align="center">
  <img src="assets/second-brain.png" alt="Claude Code Second Brain" width="820">
</p>

<h1 align="center">Claude Code Second Brain</h1>

<p align="center">
  Build your own AI second brain on Claude Code: a skill that plans it with you and builds it step by step,
  plus the working second brain it's modeled on, to try first.
</p>

---

This is how I run my business with Claude Code: a second brain that remembers everything and keeps that memory
accurate, works with my email, calendar and tasks, holds how I do my work in skills, and runs things on a schedule.
The **create-second-brain-prd** skill turns what you need into a phased plan your agent builds with you, and the rest
of this repo is a full working copy of my second brain (with made-up people and clients) that every phase points to.

## Set it up: one prompt to your agent

Give this repo's URL to your coding agent (Claude Code, in the terminal or the desktop app) and say:

```text
Help me download the second brain skill from https://github.com/coleam00/claude-code-second-brain and use it to create my own second brain.
```

It gets the skill, asks you a few questions (what you do, the apps you work in, what you want off your plate), writes
your build plan, and then builds your second brain with you one phase at a time, starting with the memory.

Want to do it by hand? Follow [For your agent](#for-your-agent-set-up-their-second-brain) yourself: it's written as a
checklist.

## What's in here

| What | Where | What it gives you |
|---|---|---|
| **create-second-brain-prd** skill | [`.claude/skills/create-second-brain-prd/`](.claude/skills/create-second-brain-prd/SKILL.md) | Interviews you and writes a phased build plan for your own second brain, every phase pointing at the files here that already do that job |
| **The working second brain** | `Wiki/`, `Memory/`, `.claude/` | My second brain with made-up data: open it in Claude Code and try it |
| **Its skills** | [`.claude/skills/`](.claude/skills) | check-in, email-draft, reflect, llm-wiki, memory-lint, integrations, and weekly-review (built live in the video) |
| **Its hooks** | [`.claude/settings.json`](.claude/settings.json), [`.claude/hooks/`](.claude/hooks) | Memory loads into every session and what happened gets saved at the end, without asking |

## How it works

Four parts, each one folder of plain files:

| | What it is | Here |
|---|---|---|
| **Context** | The memory: an [LLM wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) of people, clients, projects and ideas, plus a memory layer for what's true right now, daily logs and drafts | `Wiki/`, `Memory/` |
| **Connections** | Email, calendar, tasks and chat through one small command line, with only the access the work needs (drafts, never sends) | `.claude/skills/integrations/` |
| **Capabilities** | Skills: how each job gets done, each with its own scripts | `.claude/skills/` |
| **Cadence** | Hooks for every session, plus skills that run on a schedule (routines keep running with your computer off) | `.claude/settings.json`, `.claude/scripts/` |

Two ideas do most of the work:
- **Index first.** Every session starts with the indexes loaded (`Memory/MEMORY.md`, `Wiki/index.md`), so the agent
  follows one link to the page it needs instead of searching everything. No database needed.
- **Current State and Log.** Every page keeps one dated line per thing that changes (replaced when it changes, the
  old line moved to the Log) and an append-only Log of what happened. That's what keeps it from answering with stale
  facts.

The full rules and folder map are in [`CLAUDE.md`](CLAUDE.md).

## Try the working second brain

You need [Claude Code](https://code.claude.com) and Python 3.10 or newer.

```bash
git clone https://github.com/coleam00/claude-code-second-brain.git
cd claude-code-second-brain
claude
```

Trust the folder when asked (that's what lets the hooks load the memory), then try:

- "Who's Priya and what does she need from me?" (answered from the memory every session loads)
- "Run the check-in" (reads the inbox, calendar, tasks and Slack, flags conflicts, drafts replies)
- `/weekly-review` (one HTML page of what changed this week, what's stale and what clashes)
- "What does the wiki say about how far an index scales?"
- "Lint memory" (checks the structure; stale facts are what the check-in, reflect and the weekly review catch)

Good to know:
- **It lives on Sun Dec 6, 2026.** `DEMO_NOW` in `.claude/settings.json` pins the date so the made-up week looks
  current whenever you open it.
- **A few problems are planted on purpose:** the Northwind workshop moved but its Current State line still has the old
  dates, two commitments clash on Tue 12/8, a replay due 12/4 was never posted, and a new wiki source contradicts an
  older page. The check-in and the weekly review find them.
- **Every session that ends saves a summary** to today's daily log with a short background `claude -p` call on your
  account. Set `SECOND_BRAIN_NO_FLUSH=1` to turn it off.
- **Headless runs** (`claude -p`, schedules) use the project's permissions only after you've trusted the folder once
  in an interactive session, or with `--allowedTools` as `.claude/scripts/scheduled_*.py` do.
- Open the folder as an [Obsidian](https://obsidian.md) vault to read and edit everything by hand.

**Prefer to start from this one?** Fill in `Memory/USER.md` and `Memory/SOUL.md`, clear the made-up pages in `Wiki/`
and `Memory/`, replace `DEMO_NOW` with `"SECOND_BRAIN_TZ": "<your IANA timezone>"` in the `env` block of
`.claude/settings.json`, swap "Cole" for your name (`grep -rl Cole CLAUDE.md .claude` lists the files), and connect
your accounts ("Going live" in [`.claude/skills/integrations/SKILL.md`](.claude/skills/integrations/SKILL.md)).

## Commands

Run from the repo root (`python3` or `python`):

```bash
python3 .claude/skills/integrations/scripts/query.py all     # everything a check-in sees
python3 .claude/scripts/memory_lint.py                       # health check of the whole brain
python3 .claude/skills/llm-wiki/scripts/wiki_ops.py lint     # wiki structure check
python3 .claude/hooks/session_start.py --print               # exactly what every session loads
```

---

## For your agent: set up their second brain

You are setting this up **for** the person. Do every step yourself and check it worked before the next. Ask them only
what you can't find out. Never copy the demo's made-up people, clients or notes into their second brain, never read
or print credential files (they put those in place themselves), never use sudo or an admin password, and ask before
anything that leaves this machine (connecting an account, pushing to GitHub, creating a routine). If a step fails
twice, stop and tell them why.

### 1. Get this repo

`git clone --depth 1 https://github.com/coleam00/claude-code-second-brain ~/claude-code-second-brain` (or `git pull`
there if it's already cloned). If git is missing, install it first. This clone stays as the **reference**: the skill
reads its files while it plans, and the build copies from them. Never build inside it.

### 2. Install the skill

Copy `~/claude-code-second-brain/.claude/skills/create-second-brain-prd` into `~/.claude/skills/` so it's available
from any folder. Skills load when a session starts, so for this session read its `SKILL.md` and follow it directly;
from their next session on, `/create-second-brain-prd` works anywhere.

### 3. Ask first, in one message

- **Where should it live?** A new folder (default `~/my-second-brain`).
- **Do they want to fill out the requirements template themselves,** or answer questions now? The template is
  `.claude/skills/create-second-brain-prd/my-second-brain-requirements.md` (a filled-out example is next to it).
- **Do they use Obsidian?** (Optional: the brain is a folder of markdown either way.)

### 4. Plan it with the skill

Follow the skill: interview them one question at a time (or read their filled template), read the reference files it
lists, research their apps, and write the plan to `<their folder>/.agent/plans/second-brain-prd.md`. Show them the
phases in a few lines and ask if anything is missing before building.

### 5. Build it, one phase at a time

Start with Phase 1 (the LLM wiki and the memory layer, seeded from their answers) and continue in the plan's order.
After each phase, prove it works the way the plan says (run its commands, open a fresh session in their folder and
check the memory loads), update their `CLAUDE.md`, and tell them what changed. Connecting a real account, a schedule
or a routine waits for their OK.

### 6. Finish

Tell them what's built, where it lives, how to open it (`cd <their folder>` then `claude`), and the next phase in the
plan. Suggest the first things to say to it, from the skills the plan built (for example "Run the check-in").

---

## License

MIT
