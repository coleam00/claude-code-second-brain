---
title: "Scheduled Agents"
type: concept
created: 2026-11-26
updated: 2026-11-28
sources: [2026-11-23-agents-on-a-timer, 2026-11-17-skills-are-folders]
related: ["[[agent-memory]]", "[[agent-skills]]", "[[scheduled-agents-vs-chat-sessions]]"]
tags: [agents, scheduling]
---
# Scheduled Agents

## Definition

An agent that runs on a timer with nobody watching: it wakes, does one small job, writes down what it found, and stops.

## How It Works

- Every run starts cold. It reads its memory files first and writes back before it exits ([[agent-memory]]).
- It runs the same skills as an interactive session, so it behaves like the run you watched ([[agent-skills]]).
- It reports only what changed; a run with nothing new logs one line.
- It drafts anything that would leave the machine; a person sends.

## Key Points

- Files are a scheduled run's only continuity; without write-back the next run repeats the same discovery ([[sources/2026-11-23-agents-on-a-timer]]).
- Quiet by default: an agent that repeats the same alert gets muted and stops being useful ([[sources/2026-11-23-agents-on-a-timer]]).
- Fixing a skill fixes both the scheduled and the interactive run ([[sources/2026-11-23-agents-on-a-timer]]).
- Scheduled agents fail silently, so log every run and alert when runs stop arriving ([[sources/2026-11-23-agents-on-a-timer]]).

## Related Concepts

[[agent-memory]], [[agent-skills]], [[evals]], [[scheduled-agents-vs-chat-sessions]]

## Source History

- [[sources/2026-11-23-agents-on-a-timer]] - cold starts, quiet by default, narrow permissions, watching the timer.
- [[sources/2026-11-17-skills-are-folders]] - skills as the shared unit between scheduled and interactive runs.
