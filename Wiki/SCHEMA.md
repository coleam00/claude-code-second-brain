# Wiki Schema

_Conventions for this wiki. Read before any ingest, query or lint._

## What goes here

Everything Cole knows, as pages: the people, clients and projects in his work (entities), ideas and how he works (concepts), what he has read (raw sources and their summaries) and side-by-side comparisons. This is the Karpathy LLM-wiki part of the second brain. `Memory/` sits on top of it in the same folder: what is true right now (the MEMORY.md index), daily logs, drafts, and who Cole is.

## Three layers

1. `raw/` - the source documents, saved once and **never modified** (a hook blocks edits).
2. The wiki pages - written and rewritten by the agent as understanding grows.
3. This file - the rules both follow.

## Page types and folders

| Type | Folder | Name |
|---|---|---|
| source | `sources/` | `YYYY-MM-DD-kebab-title.md` (same name as its raw file) |
| concept | `concepts/` | `kebab-case-name.md` |
| entity | `entities/` | `kebab-case-name.md`: a person, client, project or repo (once it shows up in 3+ separate files) |
| comparison | `comparisons/` | `topic-a-vs-topic-b.md` |
| overview | root | `overview.md` |

Lowercase kebab-case. No spaces, no underscores.

## Frontmatter (every page)

```yaml
title: Page Title
type: entity | concept | source | comparison | overview
created: YYYY-MM-DD
updated: YYYY-MM-DD
sources: [source-filename-1, source-filename-2]
related: ["[[concept-page]]", "[[other-page]]"]
tags: [agents, memory]
```

- Source pages add `source_url`, `author`, `publication_date`.
- Comparison pages add `comparing: ["[[topic-a]]", "[[topic-b]]"]`.
- Links inside frontmatter are always quoted strings, so Obsidian shows them as properties.

## Pages that keep state

Entity pages, and the how-I-work concept pages (workshop playbook, content workflow and so on), carry two sections:

- `## Current State`: one dated line per key, `- **Key** (YYYY-MM-DD): value`, REPLACED when it changes, the old line moved verbatim to `## Log`.
- `## Log`: append-only, `- (YYYY-MM-DD) what happened`. A hook blocks edits to existing lines.

Each one is listed in `Memory/MEMORY.md` (the index loaded every session) as well as here.

## Linking

- `[[wiki-link]]` between wiki pages; links go both ways.
- Cite claims with the source page, path-qualified so it never resolves to the raw file of the same name: "According to [[sources/2026-11-02-context-is-a-budget]]..."
- Every page needs at least one inbound link (source pages are covered by the index).

## Contradictions

When two pages disagree, never resolve it silently. Add to BOTH pages:

```yaml
contradicted_by: "[[other-page]]"
contradiction_note: "One sentence on what they disagree about."
```

Then mention it in the log entry. Cole decides which holds.

## Ordering rule

Ingest one source at a time. Write the source summary first, then build concept pages from the summary, not from memory, so citations match what the summary says.

## Log format

```
## [YYYY-MM-DD] ingest | Source Title
## [YYYY-MM-DD] query | "Question asked"
## [YYYY-MM-DD] lint | Health check
```
