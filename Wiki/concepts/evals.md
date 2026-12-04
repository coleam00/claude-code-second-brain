---
title: "Evals"
type: concept
created: 2026-11-20
updated: 2026-11-20
sources: [2026-11-16-evals-for-agent-workflows]
related: ["[[agent-memory]]"]
tags: [evals, testing]
---
# Evals

## Definition

Repeatable checks that tell you whether an agent workflow actually works, and whether a change made it better or worse.

## How It Works

- Outcome checks, trajectory checks, and holdout tests the agent never sees.
- Start with about ten real cases graded by hand; automate the grading you agree with.
- Re-run on every change to prompts, tools or models.

## Key Points

- Read the failures, not the score ([[sources/2026-11-16-evals-for-agent-workflows]]).
- Run each case at least twice; trust only stable verdicts.

## Related Concepts

[[agent-memory]], [[context-engineering]]

## Source History

- [[sources/2026-11-16-evals-for-agent-workflows]] - the three kinds of checks and the ten-case start.
