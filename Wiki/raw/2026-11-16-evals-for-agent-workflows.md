# Evals for Agent Workflows

_Saved 2026-11-20. Talk notes by Dana, published 2026-11-16 at example.com/talks/agent-evals._

An agent that passes your demo is not an agent that works. Evals for agent workflows check the whole path, not one answer:

- **Outcome checks:** did the task end in the right state? Tests pass, the file exists, the record changed.
- **Trajectory checks:** did it get there sensibly? Right tools, no loops, no destructive shortcuts.
- **Holdout tests:** checks the agent never sees while it works. If the agent can read the tests, it builds to the tests.

Start with ten real cases, not a thousand synthetic ones. Grade them by hand once, then automate the grading you agree with. Re-run them on every change to prompts, tools or models. Read the failures, not the score: a score moving from 70 to 80 tells you nothing until you know which cases flipped and why.

Nondeterminism is real. Run each case at least twice and trust only the verdicts that are stable across runs.
