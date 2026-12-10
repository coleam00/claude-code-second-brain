---
name: weekly-review
description: Weekly review of the whole second brain as one HTML page in reviews/ - Current State lines that a newer log contradicts, Active Items past their due date with no log showing them done, days with two or more commitments (time clashes first), what changed this week page by page with a change count per client page, and when things were added to the wiki. Problems first, every flag links to its note. Use when Cole says "weekly review", "review my week", "what changed this week", "review the second brain", or at the end of the week, even if he doesn't say review.
---

# Weekly review

One page, problems first, every flag linked back to the note it came from. The script gathers and renders; you judge the flags that need reading.

The review **reports, it never fixes.** Don't edit MEMORY.md or any page here. Stale lines are reflect's job, and decisions are Cole's.

## 1. Collect

```bash
python3 .claude/skills/weekly-review/scripts/weekly_review.py collect
```

This writes `reviews/<monday>_weekly-review.json` for the Monday-Sunday week that contains today. Pass `--week YYYY-MM-DD` to review another week. It reads this week's daily logs, MEMORY.md, every entity page and how-I-work page, and `Wiki/log.md`. Running it again keeps the verdicts already given.

## 2. Judge

Read the JSON. Each flag below has an `id`, a `source` (the note and line) and `evidence` (newer lines, each with its note and line). Open the source and evidence notes when the excerpt isn't enough.

| Flag | `confirmed` when | `dismissed` when |
|---|---|---|
| `contradictions` | The newer evidence changes this line's value (a date moved, a status changed) and nothing later reverses it | The evidence is about a different subject that happens to share a word or a session block |
| `overdue` | No evidence shows the item was done | An evidence line clearly shows it done (say which one) |
| `wiki.problems` | Still true now (the page still has `contradicted_by`, the log is still out of order) | Already resolved |

Record each verdict with a short note in plain words. Say what the newer value is, or why the flag doesn't apply:

```bash
python3 .claude/skills/weekly-review/scripts/weekly_review.py judge "<id>" confirmed "Moved to Tue Dec 15 - Wed Dec 16 (Elena, Fri Dec 4). Reflect should replace the line."
```

`days` (busy days and clashes) need no verdict. You may add a note to a clash day with `judge "day:YYYY-MM-DD" confirmed "<next step>"` when the next step is obvious, for example which of the two to move. Never invent a fact; if the logs don't say, the note says so.

## 3. Render

```bash
python3 .claude/skills/weekly-review/scripts/weekly_review.py render
```

This writes `reviews/<monday>_weekly-review.html`. Sections, problems first: contradicted state, overdue items, same-day commitments, what changed (per-client counts at the top), wiki activity. A flag left without a verdict shows as "Unverified". Open the page in the app's preview panel, never a browser from the shell.

## 4. Log it and report

```bash
python3 .claude/scripts/daily_log.py "Weekly review" --text "- Week of YYYY-MM-DD: N contradicted lines, N overdue, N clashes, N client page changes. Page: reviews/<monday>_weekly-review.html"
```

Then tell Cole in a few lines: the problems (each with its next step, for example "run reflect to fix the Northwind dates"), the clash days, and the path to the page. If there are no problems, say it's a clean week in one line and give the path.
