---
title: "Skills Are Folders"
type: source
created: 2026-11-22
updated: 2026-11-26
source_url: "https://example.com/notes/skills-are-folders"
author: "Lena"
publication_date: 2026-11-17
tags: [skills, agents, context]
---
# Skills Are Folders

## Summary

An agent skill is a folder: one file with a name, a one-line description and the instructions, plus scripts and reference files. Only the description is always loaded; the instructions load when the skill is used, and references only when the instructions point to them. The description decides whether the skill runs at all, so it should say when to use it in the words people say. Deterministic work goes in scripts. A skill beats a long system prompt because the prompt is paid on every turn.

## Key Claims

- Only the description is always in context; the rest loads on demand.
- A vague description means the skill never triggers.
- Instructions should be a procedure (steps, commands, checks), with long sections moved to reference files.
- Counting, formatting and checking belong in scripts the skill calls.
- Keep a skill only if real tasks come out differently with it than without it.

## Concepts Covered

- [[agent-skills]]
- [[scheduled-agents]]

## Notable Quotes

> "You can give an agent fifty procedures and pay for fifty sentences until one is needed."

## Notes

This second brain is built this way: check-in, email-draft, reflect and llm-wiki are each a folder with their own scripts.
