---
title: "Scheduled Agents vs Chat Sessions"
type: comparison
created: 2026-11-28
updated: 2026-11-28
comparing: ["[[scheduled-agents]]", "[[agent-memory]]"]
sources: [2026-11-23-agents-on-a-timer, 2026-11-09-memory-that-stays-true]
related: ["[[scheduled-agents]]", "[[agent-memory]]"]
tags: [agents, scheduling, memory]
---
# Scheduled Agents vs Chat Sessions

## Summary

The same agent can run two ways: in a chat session with a person watching and correcting, or on a timer with nobody there. The difference is where continuity lives. In a chat it lives partly in the person; on a timer it lives only in the memory files.

## Key Differences

| | Chat session | Scheduled agent |
|---|---|---|
| Who starts it | a person, with a question | a timer |
| Continuity | the conversation plus memory files | memory files only |
| Mistakes caught by | the person, in the moment | the next run, or nobody |
| Output | an answer in the chat | a log line, a draft, or nothing |
| Permissions | can ask before acting | drafts and logs only |
| Failure looks like | a wrong answer you can see | silence |

## When to Use Each

- Chat session: judgment calls, anything new, anything Cole wants to steer.
- Scheduled agent: the same small check every time (inbox, calendar, tasks), where the value is in never missing a run.

## Tradeoffs

A scheduled agent only works if memory stays true between runs ([[sources/2026-11-09-memory-that-stays-true]]) and if someone notices when runs stop ([[sources/2026-11-23-agents-on-a-timer]]). A chat session covers both with a person, but only while the person is there.

## Sources

- [[sources/2026-11-23-agents-on-a-timer]]
- [[sources/2026-11-09-memory-that-stays-true]]
