---
title: "Prompt Caching"
type: concept
created: 2026-12-05
updated: 2026-12-05
sources: [2026-12-01-prompt-caching-for-agent-loops]
related: ["[[context-engineering]]"]
tags: [caching, cost]
---
# Prompt Caching

## Definition

Reusing the processed prefix of a prompt across calls, so a repeated prefix is cheaper and faster.

## How It Works

- Order the prompt from most stable (instructions, tools, memory core) to least stable (new turns).
- Anything that changes early in the prompt breaks the cache for everything after it.

## Key Points

- An always-loaded memory core is cheap once cached ([[sources/2026-12-01-prompt-caching-for-agent-loops]]).

## Related Concepts

[[context-engineering]], [[agent-memory]]

## Source History

- [[sources/2026-12-01-prompt-caching-for-agent-loops]] - stable prefix rule.
