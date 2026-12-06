---
title: "Agent Memory"
type: concept
created: 2026-11-12
updated: 2026-11-26
sources: [2026-11-09-memory-that-stays-true, 2026-11-02-context-is-a-budget, 2026-11-23-agents-on-a-timer]
related: ["[[state-vs-event]]", "[[context-engineering]]", "[[scheduled-agents]]"]
tags: [memory, agents]
---
# Agent Memory

## Definition

What an agent keeps between sessions, and how it finds it again.

## How It Works

- Files the agent reads at session start (a core) and pages it follows links to when needed.
- The agent writes back after acting, so memory improves with use.
- Facts are split by kind: see [[state-vs-event]].

## Key Points

- The main failure is staleness: answering from the old version ([[sources/2026-11-09-memory-that-stays-true]]).
- Structure enforces rules better than instructions do.
- For an agent on a timer, memory files are the only continuity: a run that doesn't write back makes the next run repeat its work ([[sources/2026-11-23-agents-on-a-timer]]).

## Related Concepts

[[state-vs-event]], [[context-engineering]], [[retrieval]], [[scheduled-agents]], [[scheduled-agents-vs-chat-sessions]]

## Source History

- [[sources/2026-11-09-memory-that-stays-true]] - staleness as the main failure; structure over instructions.
- [[sources/2026-11-02-context-is-a-budget]] - the always-loaded core.
- [[sources/2026-11-23-agents-on-a-timer]] - cold starts make write-back mandatory.
