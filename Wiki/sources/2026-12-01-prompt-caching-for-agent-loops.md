---
title: "Prompt Caching for Agent Loops"
type: source
created: 2026-12-05
updated: 2026-12-05
source_url: "https://example.com/eng/prompt-caching"
author: "Ravi"
publication_date: 2026-12-01
tags: [caching, cost, agents]
---
# Prompt Caching for Agent Loops

## Summary

Agent loops resend a nearly identical prefix; prompt caching reuses it, so a stable prefix (instructions, tools, memory core first; new turns last) makes repeated calls cheap and fast. An always-loaded memory core costs little once cached. Claims that past roughly a hundred pages, retrieving pages by search beats navigating an index.

## Key Claims

- Order the prompt from most stable to least stable.
- A changing value early in the prompt breaks the cache for everything after it.
- An always-loaded core is cheap once cached.
- Past roughly 100 pages, retrieve by search instead of navigating an index.

## Concepts Covered

- [[prompt-caching]]
- [[context-engineering]]
- [[retrieval]]

## Notes

The 100-page claim disagrees with [[sources/2026-11-02-context-is-a-budget]] (several hundred pages). Flagged on [[retrieval]] and [[context-engineering]].
