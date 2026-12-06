---
title: Factory Principles
type: concept
tags: [factory, lessons]
related:
  - "[[software-factory]]"
  - "[[factory-console]]"
created: 2026-10-01
updated: 2026-11-21
---
# Factory Principles

What building and running the software factory has taught. Read before changing how the factory works.

## Current State
<!-- Keyed. Exactly one entry per key, REPLACED on update, always dated. -->
- **Validation first** (2026-10-01): a stage is done when its check passes, not when the agent says so. Every PR carries the evidence.
- **Small PRs** (2026-11-14): one issue, one PR. Parallel PRs touching shared files conflict with main; sequence them.
- **Agents over scripts** (2026-10-12): when a step needs judgment, give it to an agent with a clear brief instead of a growing pile of rules in code.
- **Stop with the stop file** (2026-10-16): halt the factory with its stop file, never by disabling its scheduled task; the watchdog fires laps on its own.
- **Live demos need a fallback** (2026-10-19): keep a branch with the finished result before any live run.
- **Watch the first lap** (2026-10-20): arm a monitor before lap 1 and answer owner questions within minutes.

## Log
<!-- Append-only. Never edit or delete an entry. -->
- (2026-10-01) Started this page after the first unattended night.
- (2026-10-16) Disabling the task did not stop the factory; the watchdog kept firing. Stop file rule added.
- (2026-10-20) A factory sat 4 hours on an unanswered owner question. Watch-the-first-lap rule added.
- (2026-11-14) Head-to-head build: parallel PRs conflicted; small-PR rule tightened.
- (2026-11-21) Usage guard added after a live run nearly hit the weekly limit.

## Related

Applies to the [[software-factory]] and the [[factory-console]].
