---
title: "Agents on a Timer"
type: source
created: 2026-11-26
updated: 2026-11-26
source_url: "https://example.com/posts/agents-on-a-timer"
author: "Omar"
publication_date: 2026-11-23
tags: [agents, scheduling, memory]
---
# Agents on a Timer

## Summary

Scheduled agents wake on a timer, do a small job and stop. Each run starts cold, so what the agent knows must live in files it reads first, and what it learns must be written back before it exits. Quiet by default (report only what changed, log one line when nothing did), narrow permissions (drafts, never sends), the same skills as interactive sessions, and a log of every run so a stopped timer gets noticed.

## Key Claims

- A scheduled run has no history and no one to ask; files are its only continuity.
- If a run does not write back, the next run repeats the same discovery.
- Report only what changed; a run with nothing new logs one line.
- Anything that leaves the machine is a draft for a person.
- Use the same skills on the timer as in interactive sessions.
- Scheduled agents fail silently; log every run and alert when runs stop.

## Concepts Covered

- [[scheduled-agents]]
- [[agent-memory]]
- [[evals]]

## Notable Quotes

> "Nothing happening looks exactly like nothing to report."

## Notes

Same shape as the scheduled check-in here: it runs the check-in skill, logs `CHECKIN_OK` when nothing is new, and drafts instead of sending.
