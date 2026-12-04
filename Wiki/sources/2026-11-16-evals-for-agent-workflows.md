---
title: "Evals for Agent Workflows"
type: source
created: 2026-11-20
updated: 2026-11-20
source_url: "https://example.com/talks/agent-evals"
author: "Dana"
publication_date: 2026-11-16
tags: [evals, agents, testing]
---
# Evals for Agent Workflows

## Summary

Agent evals check the whole path: outcome checks, trajectory checks, and holdout tests the agent never sees. Start from ten real cases graded by hand, automate the grading you agree with, re-run on every change, read failures instead of scores, and run each case twice because of nondeterminism.

## Key Claims

- Holdout tests must be invisible to the agent while it works.
- Ten real cases beat a thousand synthetic ones to start.
- Only trust verdicts that are stable across runs.

## Concepts Covered

- [[evals]]

## Notes

Good prep reading for the 12/11 community workshop on evals.
