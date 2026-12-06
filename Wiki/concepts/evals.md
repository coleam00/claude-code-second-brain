---
title: "Evals"
type: concept
created: 2026-11-20
updated: 2026-11-26
sources: [2026-11-16-evals-for-agent-workflows, 2026-11-19-plan-before-you-build, 2026-11-23-agents-on-a-timer]
related: ["[[agent-memory]]", "[[agent-skills]]", "[[scheduled-agents]]"]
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
- Name the validation commands in the plan, before the build, so the work ends in evidence instead of "done" ([[sources/2026-11-19-plan-before-you-build]]).
- A scheduled agent needs its runs logged too: when it breaks, nothing happens, which looks like nothing to report ([[sources/2026-11-23-agents-on-a-timer]]).

## Related Concepts

[[agent-memory]], [[context-engineering]], [[agent-skills]], [[scheduled-agents]]

## Source History

- [[sources/2026-11-16-evals-for-agent-workflows]] - the three kinds of checks and the ten-case start.
- [[sources/2026-11-19-plan-before-you-build]] - validation commands belong in the plan.
- [[sources/2026-11-23-agents-on-a-timer]] - log every scheduled run; silent failure.
