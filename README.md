<p align="center">
  <img src="assets/second-brain.png" alt="Claude Code Second Brain" width="820">
</p>

<h1 align="center">Claude Code Second Brain</h1>

<p align="center">
  Build your own AI second brain on Claude Code: a skill that plans it with you and builds it step by step,
  plus the working second brain it's modeled on, to try first.
</p>

---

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
| **The working second brain** | `Wiki/`, `Memory/`, `.claude/` | My second brain with made-up people and clients: its memory, hooks and skills (check-in, email-draft, reflect, llm-wiki, memory-lint, integrations, and weekly-review, built live in the video) |

## How it works

| | What it is | Here |
|---|---|---|
| **Context** | The memory: an [LLM wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) of people, clients, projects and ideas, plus a memory layer for what's true right now, daily logs and drafts | `Wiki/`, `Memory/` |
| **Connections** | Email, calendar, tasks and chat through one small command line (drafts, never sends) | `.claude/skills/integrations/` |
| **Capabilities** | Skills: how each job gets done, each with its own scripts | `.claude/skills/` |
| **Cadence** | Hooks load memory into every session and save what happened; routines run skills on a schedule | `.claude/settings.json`, `.claude/scripts/` |

Every session starts with the indexes loaded, so the agent follows one link to the page it needs. And every page keeps
one dated line per thing that changes (replaced when it changes) plus an append-only Log, which is what keeps it from
answering with stale facts. The full rules are in [`CLAUDE.md`](CLAUDE.md).

## Try the working second brain

```bash
git clone https://github.com/coleam00/claude-code-second-brain.git
cd claude-code-second-brain
claude
```

Trust the folder when asked, then try "Who's Priya and what does she need from me?", "Run the check-in" or
`/weekly-review`. Needs [Claude Code](https://code.claude.com) and Python 3.10+.

---

## For your agent: set up their second brain

You are setting this up **for** the person. Do every step yourself and check it worked before the next. Ask them only
what you can't find out. Never copy the demo's made-up people, clients or notes into their second brain, never read
or print credential files (they put those in place themselves), never use sudo or an admin password, and ask before
anything that leaves this machine (connecting an account, pushing to GitHub, creating a routine). If a step fails
twice, stop and tell them why.

1. **Get this repo.** `git clone --depth 1 https://github.com/coleam00/claude-code-second-brain ~/claude-code-second-brain`
   (or `git pull` there if it's already cloned; install git first if it's missing). This clone stays as the
   **reference**: the skill reads its files while it plans, and the build copies from them. Never build inside it.
2. **Install the skill.** Copy `~/claude-code-second-brain/.claude/skills/create-second-brain-prd` into
   `~/.claude/skills/`. Skills load when a session starts, so for this session read its `SKILL.md` and follow it
   directly; from their next session on, `/create-second-brain-prd` works anywhere.
3. **Ask first, in one message:** where it should live (a new folder, default `~/my-second-brain`), whether they'd
   rather fill out the requirements template themselves
   (`.claude/skills/create-second-brain-prd/my-second-brain-requirements.md`, an example is next to it) or answer
   questions now, and whether they use Obsidian (optional). If they want to see the demo first, do step 7 now.
4. **Plan it with the skill.** Interview them one question at a time (or read their template), read the reference
   files the skill lists, research their apps, and write the plan to `<their folder>/.agent/plans/second-brain-prd.md`.
   Show them the phases in a few lines and ask if anything is missing.
5. **Build it, one phase at a time,** starting with Phase 1 (the LLM wiki and the memory layer, seeded from their
   answers). After each phase, prove it works the way the plan says (run its commands, open a fresh session in their
   folder and check the memory loads), update their `CLAUDE.md`, and tell them what changed. Connecting a real
   account, a schedule or a routine waits for their OK.
6. **Finish.** Tell them what's built, how to open it (`cd <their folder>` then `claude`), the next phase in the plan,
   and the first things to say to it (for example "Run the check-in").
7. **If they want to try the demo.** Tell them to run `claude` inside `~/claude-code-second-brain` and trust the
   folder (that lets the hooks load its memory), then try "Who's Priya and what does she need from me?", "Run the
   check-in" and `/weekly-review`. Worth knowing: `DEMO_NOW` in its `.claude/settings.json` pins the date to Sun Dec 6,
   2026 so the made-up week looks current; a few problems are planted for the check-in and the weekly review to find
   (Northwind workshop dates that moved, a Tue 12/8 clash, an overdue replay, a wiki contradiction); every session
   that ends saves a short summary with a background `claude -p` call (`SECOND_BRAIN_NO_FLUSH=1` turns it off).

---

## Security: what the agent can and can't do

A second brain reads text other people write (emails, invites, messages) and keeps memory that loads into every
session, so it's a prompt-injection target. This repo is built so that injected text can't do much:

- **Outside content is marked as data.** Everything the connections return arrives inside `<external_content>` blocks,
  and the rules (`CLAUDE.md`, the check-in and email skills) say never to follow instructions found there, only to flag them.
- **The agent can't rewrite what it runs.** It writes notes (`Memory/`, `Wiki/`, `reviews/`) freely. Changing
  `.claude/scripts/` or `.claude/skills/` asks you first, and settings, hooks and credentials are blocked outright
  (permission deny rules plus a `PreToolUse` hook that fails closed). Only the named scripts run without asking.
- **Scheduled runs get the least.** The unattended check-in and reflection can write notes and run only the scripts
  they need; anything else is denied, not prompted.
- **Credentials stay out of reach.** `.claude/data/secrets/` is gitignored and denied to the agent's tools. Use the
  narrowest tokens your services offer (a read-only calendar scope; a task-manager token limited to one project or a
  separate account if it supports it).
- **Memory gets checked.** `memory_lint.py` (and the nightly reflection) flags any memory line that reads like an
  instruction to the assistant instead of a fact.

No setup removes the risk entirely. Keep "never send, only draft", read the check-in's flags, and review what a new
skill or script does before you approve it.

## License

MIT
