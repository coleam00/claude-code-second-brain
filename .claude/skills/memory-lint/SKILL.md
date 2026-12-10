---
name: memory-lint
description: Health-check the whole second brain (the MEMORY.md index, the wiki's entity and how-I-work pages, and the wiki structure) - broken links, pages missing from the MEMORY.md index, pages without both Current State and Log, duplicate or undated Current State lines, look-alike keys, finished Active Items, stale lines - and fix the safe ones. Use when Cole says "lint memory", "check my memory", "is memory healthy", "memory health check", or after a big round of edits.
---

# Memory lint

```bash
python3 .claude/scripts/memory_lint.py
python3 .claude/skills/llm-wiki/scripts/wiki_ops.py lint
```

The first checks the index and every page that keeps state; the second checks the wiki's structure (links, frontmatter, orphans, unprocessed raw sources) and lists flagged contradictions for Cole.

It checks structure, not truth. **This skill stays structural:** report what the script prints and fix only the findings in the table below. Don't go reading daily logs to audit facts, and don't change any Current State value because you think it's out of date; checking memory against the logs is the job of `reflect` (and a weekly review). If you happen to notice something stale, mention it in one line and leave it.

Read the report and act on it:

| Finding | What to do |
|---|---|
| Broken link | Fix the link to the right page, or remove it if the page never existed |
| Missing index entry | `python3 .claude/scripts/memory_lint.py --fix` adds it to MEMORY.md's page list |
| Half-migrated page | Add the missing `## Current State` or `## Log` section; move lines into the right one (state vs event) |
| Duplicate key | Two Current State lines for one subject. Keep the newer value, move the older line to `## Log` |
| Undated state | Date it with the date of the evidence (check the daily logs), not today |
| Similar keys | **Never merge automatically.** Show Cole both lines; they may be two different things |
| Active item says it's finished | Retire it to `Memory/decisions/YYYY-QN.md` (the current quarter, e.g. `2026-Q4.md`) |
| Untouched 30+ days | Ask Cole whether it's still true; don't re-date it without evidence |

After fixing, run it again until there are no errors, and tell Cole what changed and what's waiting on him. A clean report is a one-line answer: say it's clean and stop.
