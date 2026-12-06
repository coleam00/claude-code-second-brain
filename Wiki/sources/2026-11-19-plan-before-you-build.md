---
title: "Plan Before You Build"
type: source
created: 2026-11-21
updated: 2026-11-22
source_url: "https://example.com/posts/plan-before-you-build"
author: "Sam"
publication_date: 2026-11-19
tags: [planning, agents, coding]
---
# Plan Before You Build

## Summary

Plan-then-execute for coding agents. Ask the agent for a written plan first (files to touch, steps in order, the commands that prove each step), review the plan instead of the code, then build in a fresh session that reads only the plan. Validation commands belong inside the plan, so the build ends in evidence. Keep the planning procedure as a reusable command so every plan has the same sections.

## Key Claims

- Most bad agent PRs come from a plan nobody reviewed.
- A wrong plan is cheap to fix; the same mistake in a finished PR is expensive.
- Build in a fresh session that reads only the plan, not the planning session's dead ends.
- A plan that names its checks ends in evidence; one without them ends in "done".
- Package the planning procedure as a reusable command.

## Concepts Covered

- [[agent-skills]]
- [[evals]]

## Notable Quotes

> "Read the plan, not the code."

## Notes

Matches how the [[software-factory]] runs: plan, build and validate are separate stages, and each stage hands its answers forward.
