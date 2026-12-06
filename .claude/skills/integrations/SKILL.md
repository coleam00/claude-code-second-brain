---
name: integrations
description: Read Cole's email, calendar, tasks and Slack through one small command line. Use whenever a question or another skill needs his inbox, an email thread, what's on his calendar, his tasks or recent Slack messages - "what's in my inbox", "what's on Tuesday", "anything overdue", "check Slack". The check-in and email-draft skills call it too. Read-only: it never sends, posts or changes anything.
---

# Integrations

One command line over every place Cole works. Skills call it; nothing else touches an API.

```bash
python3 .claude/skills/integrations/scripts/query.py all                      # everything a check-in sees, one call
python3 .claude/skills/integrations/scripts/query.py gmail unread [--hours 72]
python3 .claude/skills/integrations/scripts/query.py gmail thread <thread_id>
python3 .claude/skills/integrations/scripts/query.py calendar today
python3 .claude/skills/integrations/scripts/query.py calendar upcoming [--days 7]
python3 .claude/skills/integrations/scripts/query.py tasks [overdue|today|soon] [--days 7]
python3 .claude/skills/integrations/scripts/query.py slack recent [--hours 48]
```

## Rules

- `all` is for check-ins. For a quick question about one thing, use the narrow command.
- Run each command on its own from the repo root, exactly as written.
- Read-only. Replies are drafts in `Memory/drafts/active/` (the email-draft skill); Cole sends everything himself.
- Each source is live or reads made-up fixture data, set per source in `.claude/data/connections.json`. Never read `.claude/data/` directly; if a live source is unreachable the output says it fell back to the fixture.

## Adding a service

One file in `scripts/connections/` with the same small functions (`list_...`, `format_...`), one line in `query.py`. The skills that call it don't change.
