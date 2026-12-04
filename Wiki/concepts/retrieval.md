---
title: "Retrieval"
type: concept
created: 2026-11-08
updated: 2026-12-05
sources: [2026-11-02-context-is-a-budget, 2026-12-01-prompt-caching-for-agent-loops]
related: ["[[context-engineering]]", "[[retrieval-vs-llm-wiki]]"]
tags: [retrieval, search]
contradicted_by: "[[context-engineering]]"
contradiction_note: "This page says search should take over past roughly 100 pages; context-engineering says an index-first wiki holds up to several hundred."
---
# Retrieval

## Definition

Finding the right material for a task: by navigating an index and links, or by searching (keyword or vector).

## How It Works

- **Navigation:** the agent reads an index, picks a page, follows links. Explainable, no infrastructure.
- **Search:** the agent queries an index of chunks and gets the closest matches. Scales further, harder to inspect.

## Key Points

- Past roughly 100 pages, retrieving by search beats navigating an index ([[sources/2026-12-01-prompt-caching-for-agent-loops]]).
- Search works best as a fallback behind navigation, not a replacement ([[sources/2026-11-02-context-is-a-budget]]).

## Related Concepts

[[context-engineering]], [[agent-memory]], [[retrieval-vs-llm-wiki]]

## Source History

- [[sources/2026-11-02-context-is-a-budget]] - search as fallback.
- [[sources/2026-12-01-prompt-caching-for-agent-loops]] - the 100-page threshold.
