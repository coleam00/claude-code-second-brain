---
title: "Agent Skills"
type: concept
created: 2026-11-22
updated: 2026-11-26
sources: [2026-11-17-skills-are-folders, 2026-11-19-plan-before-you-build]
related: ["[[context-engineering]]", "[[scheduled-agents]]", "[[skills-vs-long-prompts]]"]
tags: [skills, agents]
---
# Agent Skills

## Definition

A packaged procedure an agent loads only when a task calls for it: a folder with a short description, the instructions, and any scripts or reference files they use.

## How It Works

- The description is always loaded; it decides when the skill runs.
- The instructions load when the skill is used; reference files only when the instructions point to them.
- Deterministic steps (counting, formatting, checking) live in scripts the skill calls.
- A repeatable procedure, like writing a plan with fixed sections, is a good candidate for a skill.

## Key Points

- Many procedures cost little until one is needed, because only descriptions stay in context ([[sources/2026-11-17-skills-are-folders]]).
- Write the description as when-to-use, in the words people say, or the skill never triggers ([[sources/2026-11-17-skills-are-folders]]).
- Keeping the planning procedure as a reusable command gives every plan the same sections, which makes plans fast to review ([[sources/2026-11-19-plan-before-you-build]]).
- Keep a skill only if real tasks come out differently with it than without it ([[sources/2026-11-17-skills-are-folders]]).

## Related Concepts

[[context-engineering]], [[scheduled-agents]], [[evals]], [[skills-vs-long-prompts]]

## Source History

- [[sources/2026-11-17-skills-are-folders]] - the folder shape, the description as trigger, scripts for deterministic work.
- [[sources/2026-11-19-plan-before-you-build]] - the planning procedure as a reusable command.
