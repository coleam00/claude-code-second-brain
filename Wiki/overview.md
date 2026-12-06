---
title: "Wiki Overview"
type: overview
created: 2026-11-08
updated: 2026-12-05
related: ["[[context-engineering]]", "[[agent-memory]]", "[[evals]]", "[[agent-skills]]", "[[scheduled-agents]]"]
tags: [overview]
---
# Wiki Overview

## The Central Narrative

Agents get better when what they see is curated, kept true, and checked. The wiki so far covers three parts of that: what goes into the context ([[context-engineering]], [[prompt-caching]]), how memory stays accurate over time ([[agent-memory]], [[state-vs-event]]), and how to know an agent workflow works ([[evals]]). Two more threads cover how agents work without a person steering every step: procedures packaged as [[agent-skills]] and agents that run on a timer ([[scheduled-agents]]).

## Three Pillars

1. **Curate the context.** Small always-loaded core, everything else read on demand from an index.
2. **Keep memory true.** State replaced, events appended, structure over instructions.
3. **Measure.** Real cases, holdout tests, stable verdicts, and validation commands written into the plan.

## Key Tensions

- How far an index scales before search should take over: several hundred pages ([[context-engineering]]) or about 100 ([[retrieval]]). Flagged, not resolved.

## Coverage

7 sources, 8 concepts, 3 comparisons. Thin on: multi-agent coordination, cost tracking.
