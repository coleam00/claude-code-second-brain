---
title: "Context Is a Budget"
type: source
created: 2026-11-08
updated: 2026-11-08
source_url: "https://example.com/notes/context-budget"
author: "Ines"
publication_date: 2026-11-02
tags: [context, agents]
---
# Context Is a Budget

## Summary

Treats the context window as a budget: a small always-loaded core (identity, rules, current state) plus on-demand reads beats loading everything, on accuracy and cost. Recommends an index the agent reads first, trimming the least important material first, and writing back after acting.

## Key Claims

- Stale or irrelevant context lowers accuracy, not just cost.
- An index read first is cheaper than search and explainable.
- When over budget, cut reference material first and current state last.
- An index-first approach held up to several hundred pages in the author's tests; past that, add search as a fallback.

## Concepts Covered

- [[context-engineering]]
- [[retrieval]]

## Notable Quotes

> "Treat context like a budget."

## Notes

Matches how the second brain loads memory: Current State is never trimmed.
