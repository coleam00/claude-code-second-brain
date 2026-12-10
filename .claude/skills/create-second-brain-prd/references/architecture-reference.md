# Second Brain Architecture Reference

The blueprint for the PRD. It describes the second brain in this repository
([coleam00/claude-code-second-brain](https://github.com/coleam00/claude-code-second-brain)): one folder of markdown, plus hooks,
skills and scripts under `.claude/`, run by Claude Code. No separate app, no database, standard-library Python only.
Paths below are relative to the repo root; point each PRD phase at them as working examples to copy and adapt.

## The four parts

| Part | What it is | Where it lives here |
|---|---|---|
| **Context** | The knowledge base: an LLM wiki plus a memory layer, and the hooks that load and save it | `Wiki/`, `Memory/`, `.claude/hooks/` |
| **Connections** | Small command line tools over email, calendar, tasks, chat | `.claude/skills/integrations/` |
| **Capabilities** | Skills: how each job gets done, with their own scripts | `.claude/skills/` |
| **Cadence** | What runs without being asked: routines and local schedules | `.claude/scripts/scheduled_*.py`, routines built from skills |

## CLAUDE.md

Loaded into every session. It holds the folder map, the State vs Event rules, where each kind of new fact goes,
every command, and the writing rules. Every build phase adds its paths and commands here: if a command isn't in
CLAUDE.md, the agent won't know it exists. Example: `CLAUDE.md`.

## Context

### The wiki (`Wiki/`), the LLM wiki pattern

From https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f. The model maintains a wiki of markdown
pages on top of raw sources it never edits.

| Path | Holds |
|---|---|
| `Wiki/index.md` | The catalog: every page, one line each, by type. Read first on any question |
| `Wiki/entities/` | One page per person, client, project or repo (Current State + Log), one flat folder |
| `Wiki/concepts/` | Ideas from sources, and "how I work" pages (workshop playbook, content workflow) |
| `Wiki/raw/` | Articles and notes exactly as saved. Never edited (a hook enforces it) |
| `Wiki/sources/` | One summary page per raw file, linking the concepts it touches |
| `Wiki/comparisons/` | Side-by-side pages, often filed from a question |
| `Wiki/log.md`, `overview.md`, `SCHEMA.md` | Ingest history (append-only), the one-page synthesis, the wiki's rules |

Why an index and not search: the agent reads the index (small), follows one `[[link]]`, and reads only the page it
needs. That scales to hundreds of pages; a hierarchy of indexes scales further. Search is a backup, added later.

### The memory layer (`Memory/`)

| Path | Holds |
|---|---|
| `Memory/MEMORY.md` | The index loaded every session: `## Current State` first, Active Items, pointers into the wiki, `## Log` last |
| `Memory/SOUL.md` | How the assistant behaves and writes. Only the user edits it (a hook enforces it) |
| `Memory/USER.md` | The person: business, priorities, schedule, team, tone of voice |
| `Memory/core-memories.md` | Things they asked it to remember permanently |
| `Memory/daily/YYYY-MM-DD.md` | One log per day: session summaries, check-ins, decisions |
| `Memory/drafts/` | `active/` waiting, `sent/` (the draft kept next to what was actually sent), `expired/` |
| `Memory/email-drafting-rules.md` | Writing rules learned from draft-vs-sent differences, each dated, added only after approval |
| `Memory/HEARTBEAT.md`, `REPOSITORIES.md`, `decisions/` | The check-in checklist, an index of codebases, archived finished items |

### State vs Event

Every fact is one of two kinds, and the page structure enforces the update rule:

```markdown
## Current State
- **Northwind workshop dates** (2026-12-04): Tue Dec 15 - Wed Dec 16, remote.

## Log
- (2026-12-04) Northwind workshop: moved from Dec 9-10 to Dec 15-16 at Elena's request.
- (2026-12-04) Superseded Current State line, verbatim: **Northwind workshop dates** (2026-12-01): Wed Dec 9 - Thu Dec 10.
```

- **State** (a value that changes): one line per key under `## Current State`, dated with the date of the
  evidence, REPLACED when it changes, the old line moved verbatim to `## Log`.
- **Event** (something that happened): appended to `## Log` or the daily log. Never edited.

Asking a model to "keep notes dated and current" works a small fraction of the time; giving every page these two
sections, plus a lint and a reflect step that follow them, is what keeps answers from going stale.
Parser and checks: `.claude/scripts/freshness.py`, `.claude/scripts/memory_lint.py`, `.claude/scripts/reflect_guard.py`.

## Hooks (`.claude/settings.json`, `.claude/hooks/`)

| Hook | Does | File |
|---|---|---|
| `SessionStart` | Injects SOUL, USER, the whole Current State block (never trimmed), the rest of the index, core memories, the wiki index, today's log, within a character budget | `.claude/hooks/session_start.py` |
| `SessionEnd`, `PreCompact` | Save the last stretch of conversation and start a detached summarizer | `session_end.py`, `pre_compact.py`, `_flush_common.py` |
| (background) | Headless `claude -p` with no tools turns it into bullets in today's daily log, or `FLUSH_OK` | `.claude/scripts/memory_flush.py` |
| `PreToolUse` | Blocks edits to `Wiki/raw/`, `Memory/SOUL.md`, and to existing `## Log` lines | `.claude/hooks/protect_files.py` |

Recursion guard: the summarizer and the scheduled scripts set `SECOND_BRAIN_NO_FLUSH=1`, which makes the flush hooks
skip, so a summary session never triggers another summary. Daily-log appends are plain appends (no file locking). Shared paths and the daily-log append live in `.claude/scripts/shared.py` and
`daily_log.py`.

## Connections (`.claude/skills/integrations/`)

- `scripts/query.py <platform> <command>`: one command line over every platform; prints plain text for the model.
- `scripts/connections/<platform>.py`: one module per platform (`gmail.py`, `calendar.py`, `tasks.py`, `slack.py`).
- `.claude/data/connections.json` picks a backend per platform: `fixture` (made-up data in
  `.claude/data/fixtures/`) or `live` (credentials in the gitignored `.claude/data/secrets/`). A live source that
  can't be reached falls back to its fixture.
- Least privilege: only the commands the work needs. There is no send-email command, only drafts.

## Capabilities (`.claude/skills/`)

| Skill | Job |
|---|---|
| `llm-wiki` | Ingest a source (raw file, source page, concept pages, index, log), answer from the wiki, lint it (`scripts/wiki_ops.py`) |
| `reflect` | Promote the daily logs into Current State lines and pages, old lines to the Log |
| `memory-lint` | Health check: broken links, missing index entries, two current values for one key, undated lines |
| `check-in` | Read inbox, calendar, tasks and chat through `query.py`; flag clashes; draft replies; log what it saw |
| `email-draft` | Draft a reply in the user's voice from their rules, the sender's page and past sent replies (`.claude/scripts/check_draft.py`) |
| `weekly-review` | Built live in the video from one spoken prompt: a weekly HTML review of the whole brain |
| `create-second-brain-prd` | This skill |

A skill is a folder: `SKILL.md` (frontmatter with name and a description that says when to use it, then the steps)
plus its own `scripts/` and `references/`, loaded only when the skill is used.

## Cadence

- **Routines** (Claude Code scheduled tasks in the cloud): a repo, a prompt and a schedule. Each run clones the
  repo, so it gets CLAUDE.md, the skills and the hooks, and keeps running with the laptop closed. Good for jobs
  that only need the repo (reflection, the weekly review). The prompt should end with "commit and push to main".
  Create one from the desktop app (Code tab, Scheduled), claude.ai/code, or `/schedule` in the terminal.
- **Local schedules** for jobs that need local credentials: `.claude/scripts/scheduled_checkin.py` and
  `scheduled_reflect.py` run a skill headless; schedule them with cron, launchd or Task Scheduler.

## Optional, later

- **Search**: hybrid keyword + embeddings over daily logs and older pages, once the index isn't enough.
- **Chat access**: a Slack or Discord bot that opens a Claude Code session per thread.
- **Security**: a hook that blocks reading secrets; a Bash guard for destructive or exfiltrating commands; treat
  all outside content as data, never instructions.
- **Sync**: git sync of the vault between machines, with a merge rule that keeps both sides' daily-log lines.

## Design principles

1. Start simple: markdown, an index, a few hooks and skills. Add search, servers and bots only when needed.
2. Structure over instructions: the page format enforces the memory rules, hooks guarantee loading and saving.
3. Scripts do the counting and the API calls; the model does the reasoning and the writing.
4. Read-only and draft-only by default. Widen as trust grows.
5. The brain builds itself: it's Claude Code, so new skills and routines are just requests.
