# Wiki Schema

_Conventions for this wiki. Read before any ingest, query or lint._

## What goes here

External knowledge only: articles, papers, talks and research Cole reads. Nothing personal and no operational decisions; those belong in `Memory/`.

## Three layers

1. `raw/` - the source documents, saved once and **never modified** (a hook blocks edits).
2. The wiki pages - written and rewritten by the agent as understanding grows.
3. This file - the rules both follow.

## Page types and folders

| Type | Folder | Name |
|---|---|---|
| source | `sources/` | `YYYY-MM-DD-kebab-title.md` (same name as its raw file) |
| concept | `concepts/` | `kebab-case-name.md` |
| entity | `entities/` | `kebab-case-name.md` (only after 3+ mentions across sources) |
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
