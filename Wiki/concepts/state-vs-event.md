---
title: "State vs Event"
type: concept
created: 2026-11-12
updated: 2026-11-12
sources: [2026-11-09-memory-that-stays-true]
related: ["[[agent-memory]]"]
tags: [memory]
---
# State vs Event

## Definition

Two kinds of facts with opposite update rules. **State** is one current value that changes (replace it). An **event** is something that happened (append it, never edit it).

## How It Works

- State lives in a Current State section: one dated line per subject, replaced on change; the old line moves to the Log.
- Events live in an append-only Log.
- Similar subjects are reported, never merged automatically.

## Key Points

- Keeping both versions of a state fact is how memory goes stale ([[sources/2026-11-09-memory-that-stays-true]]).
- Rewriting an event destroys the history that explains the current state.

## Related Concepts

[[agent-memory]], [[context-engineering]]

## Source History

- [[sources/2026-11-09-memory-that-stays-true]] - the split and the never-auto-merge rule.
