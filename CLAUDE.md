# Cole's Second Brain

A Claude Code project that runs Cole's memory, email, calendar and tasks. Everything is markdown in this folder (an Obsidian vault), plus a few skills, hooks and scripts under `.claude/`. There is no separate app and no database.

## The core idea

Two knowledge bases in the same LLM-wiki pattern: **read the index first, follow `[[wiki-links]]` to the one page you need, do the work, then write back.** The index is the search; there is no vector database.

| | What it holds | Index (read first) |
|---|---|---|
| `Memory/` | Cole's work: people, clients, projects, decisions, daily logs, drafts | `Memory/MEMORY.md` |
| `Wiki/` | Knowledge from outside: articles and research Cole ingests. Never personal | `Wiki/index.md` |

## Folder map

| Location | Purpose | Updated by |
|---|---|---|
| `Memory/MEMORY.md` | THE index, loaded every session: `## Current State` first, then Active Items, page pointers, `## Log` last | reflect skill, every session |
| `Memory/SOUL.md` | Who the assistant is and how it writes | Cole only (a hook blocks edits) |
| `Memory/USER.md` | Cole: business, schedule, team, preferences | reflect skill |
| `Memory/core-memories.md` | Things Cole asked to remember forever | "remember this" only |
| `Memory/entities/` | One page per client, person or project | reflect, email-draft, check-in |
| `Memory/topics/` | One page per recurring theme (workshops, content, factory, support) | reflect |
| `Memory/decisions/` | Quarterly archive of finished Active Items | reflect |
| `Memory/daily/` | One log per day: session summaries, check-ins, decisions | hooks + check-in |
| `Memory/drafts/` | Email drafts: `active/` waiting, `sent/` (draft kept next to what Cole sent), `expired/` | email-draft |
| `Memory/email-drafting-rules.md` | Rules learned from draft-vs-sent differences, each with its date and evidence | Cole approves each rule |
| `Memory/HEARTBEAT.md` | The checklist every check-in follows | Cole |
| `Memory/REPOSITORIES.md` | The codebases Cole works in | reflect |
| `Wiki/` | `index.md`, `log.md`, `overview.md`, `SCHEMA.md`, `raw/` (immutable sources), `sources/`, `concepts/`, `comparisons/` | llm-wiki skill |

## State vs Event (how memory stays true)

Every fact in `Memory/` is one of two kinds:

| Kind | Example | Rule |
|---|---|---|
| **State**: one current value that changes | a workshop's dates, a release's status, an owner | Lives under `## Current State` as ONE line per subject, `- **Key** (YYYY-MM-DD): value`. When it changes, REPLACE the line in place, date it with the date of the evidence, and move the old line verbatim to `## Log`. Never add a second line for the same key. |
| **Event**: something that happened | "call 2/4 done", "v0.18 tagged" | APPEND to `## Log` (`- (YYYY-MM-DD) Subject: what happened`) or to today's daily log. Never edit or delete an existing Log line (a hook enforces it). |

- The key is the thing that has ONE status (a deal, a release, a workshop), not the company.
- A date on a Current State line means "checked as of", not "touched".
- Similar-looking keys are never merged automatically. Report them; Cole decides.
- **The vault is the only durable place.** Anything worth keeping goes in these files, not in a chat or in Claude Code's private memory.

## Where a new fact goes

1. A value that changed: the page's `## Current State` line (and the matching MEMORY.md Current State line, if there is one). Old line to `## Log`.
2. Something that happened: the page's `## Log`, or today's daily log.
3. A new time-sensitive to-do: TOP of `### Today / This Week` in MEMORY.md (the index is trimmed from the bottom).
4. A new person, client or project: give it a page only once it shows up in 3+ separate files. Add it to MEMORY.md's page list.
5. Something learned from outside (an article, a paper): the Wiki, via the llm-wiki skill. Never Memory.

## How it runs

- **Hooks** (`.claude/settings.json`): `SessionStart` loads SOUL, USER, the whole Current State block, the rest of the index, core memories and today's log into every session. `SessionEnd` and `PreCompact` save a summary of the session to today's daily log. `PreToolUse` protects raw sources, SOUL.md and every `## Log`.
- **Skills** (`.claude/skills/`): `check-in` (inbox, calendar, tasks, Slack), `email-draft`, `reflect` (promote the day into memory), `llm-wiki` (ingest, query, lint), `memory-lint`.
- **Connections** (`.claude/scripts/query.py`): Gmail, Google Calendar, tasks and Slack behind one command line. Skills never call an API directly.
- **Scheduled** (`.claude/scripts/scheduled_checkin.py`, `scheduled_reflect.py`): the same skills run headless on a timer.

## Commands

The working directory is always the repo root. Run each command on its own, exactly as written here: no `cd` prefix, no `&&` chains, no shell variables or loops. Use the Read, Grep and Glob tools to look at files instead of `cat`, `sed` or `grep`, and the Edit and Write tools to change them. Reach email, calendar, tasks and Slack only through `query.py`; never read `.claude/data/` directly.

- `query.py all` is for check-ins. For a quick question about one thing, use the narrow command (`gmail unread`, `gmail thread <id>`, `calendar upcoming`, `tasks`).
- Never launch a browser (Chrome, Edge, anything) from the shell. To check an HTML page, read the file, or open it in the app's preview panel.
- Never write absolute paths (`C:/Users/...`) into vault files or pages. Link notes vault-relative: `[[page]]`, a relative path, or `obsidian://open?vault=demo-second-brain&file=<path relative to the repo root>`.

```bash
python3 .claude/scripts/query.py all                 # everything a check-in sees
python3 .claude/scripts/memory_lint.py               # memory structure check
python3 .claude/skills/llm-wiki/scripts/wiki_ops.py lint
python3 .claude/hooks/session_start.py --print       # exactly what a new session loads
```

## Writing rules

Follow `Memory/SOUL.md` for anything written: notes, drafts, pages, reports. Plain words, no em dashes, dates as `YYYY-MM-DD` in metadata and "Tue Dec 8" in prose.
