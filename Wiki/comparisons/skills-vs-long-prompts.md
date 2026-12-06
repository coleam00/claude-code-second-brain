---
title: "Skills vs Long Prompts"
type: comparison
created: 2026-11-24
updated: 2026-11-24
comparing: ["[[agent-skills]]", "[[context-engineering]]"]
sources: [2026-11-17-skills-are-folders, 2026-11-02-context-is-a-budget]
related: ["[[agent-skills]]", "[[context-engineering]]"]
tags: [skills, context]
---
# Skills vs Long Prompts

## Summary

Two places to put a procedure the agent should follow. A long always-loaded prompt carries every procedure on every turn. A skill keeps only a one-line description loaded and pulls in the procedure when a task needs it.

## Key Differences

| | Long prompt | Skill |
|---|---|---|
| Always in context | every procedure, every turn | one description per skill |
| Cost | paid on every call | paid when the skill runs |
| Attention | diluted by procedures the task doesn't need | focused on the one procedure in use |
| Triggering | always on | depends on a good description |
| Deterministic steps | written as instructions | scripts in the skill's folder |
| Easy to test | hard: one big prompt | yes: run tasks with and without the skill |

## When to Use Each

- Long prompt: a few rules that apply to every task (identity, writing rules, current state).
- Skill: any procedure that applies to some tasks (drafting an email, a check-in, an ingest).

## Tradeoffs

A skill can fail to trigger if its description is vague; a prompt never misses but crowds out everything else. Irrelevant context lowers accuracy, not only cost ([[sources/2026-11-02-context-is-a-budget]]), which is the main argument for skills ([[sources/2026-11-17-skills-are-folders]]).

## Sources

- [[sources/2026-11-17-skills-are-folders]]
- [[sources/2026-11-02-context-is-a-budget]]
