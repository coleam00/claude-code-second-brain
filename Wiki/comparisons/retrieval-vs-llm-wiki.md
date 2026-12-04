---
title: "Retrieval vs LLM Wiki"
type: comparison
created: 2026-11-15
updated: 2026-11-15
comparing: ["[[retrieval]]", "[[context-engineering]]"]
sources: [2026-11-02-context-is-a-budget]
related: ["[[retrieval]]", "[[agent-memory]]"]
tags: [retrieval, memory]
---
# Retrieval vs LLM Wiki

## Summary

Two ways for an agent to find what it knows. Vector retrieval embeds chunks and returns the closest matches. An LLM wiki keeps an index and interlinked pages the agent navigates and rewrites as it learns.

## Key Differences

| | Vector retrieval | LLM wiki |
|---|---|---|
| Finds by | similarity of chunks | reading the index, following links |
| Infrastructure | embedding model + vector store | markdown files |
| Inspectable | hard: why did this chunk match? | easy: the index is readable |
| Improves with use | no, the chunks stay as written | yes, pages get rewritten |
| Scale | very large corpora | up to a few hundred pages comfortably |

## When to Use Each

- LLM wiki: a personal or team knowledge base you want to read yourself.
- Retrieval: very large, rarely-curated corpora, or as a fallback behind a wiki.

## Tradeoffs

The wiki costs writing effort on every ingest; retrieval costs infrastructure and loses the synthesis.

## Sources

- [[sources/2026-11-02-context-is-a-budget]]
