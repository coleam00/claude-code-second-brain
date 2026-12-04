---
title: "Context Engineering"
type: concept
created: 2026-11-08
updated: 2026-12-05
sources: [2026-11-02-context-is-a-budget, 2026-12-01-prompt-caching-for-agent-loops]
related: ["[[retrieval]]", "[[agent-memory]]", "[[prompt-caching]]"]
tags: [context, agents]
contradicted_by: "[[retrieval]]"
contradiction_note: "This page says an index-first wiki holds up to several hundred pages; retrieval says search should take over past roughly 100."
---
# Context Engineering

## Definition

Deciding what goes in front of the model, in what order, and what stays out until a task needs it.

## How It Works

- A small always-loaded core: identity, rules, current state ([[agent-memory]]).
- Everything else read on demand, found through an index the agent reads first.
- When over budget, trim reference material first, current state last.
- Put stable material first so [[prompt-caching]] can reuse it.

## Key Points

- Irrelevant context lowers accuracy, not only cost ([[sources/2026-11-02-context-is-a-budget]]).
- An index-first approach held up to several hundred pages in tests ([[sources/2026-11-02-context-is-a-budget]]).
- Writing back after acting keeps the next session's context true.

## Related Concepts

[[retrieval]], [[agent-memory]], [[prompt-caching]], [[state-vs-event]]

## Source History

- [[sources/2026-11-02-context-is-a-budget]] - the budget framing, index-first, trimming order.
- [[sources/2026-12-01-prompt-caching-for-agent-loops]] - stable prefix first.
