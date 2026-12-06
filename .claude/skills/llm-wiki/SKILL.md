---
name: llm-wiki
description: |
  Build and maintain the wiki at the heart of Cole's second brain, in the Karpathy "LLM wiki" pattern:
  raw sources stay untouched, the agent writes and rewrites interlinked pages on top of them (entities,
  concepts, sources, comparisons), and an index read first replaces search. Three operations: ingest
  a source, query the wiki, lint it.
  Use when Cole says "ingest this", "add this article to the wiki", "what does the wiki say about",
  "query the wiki", "lint the wiki", or shares an article or paper to keep.
---

# LLM Wiki

Three layers: `Wiki/raw/` (immutable sources), the wiki pages (yours to write), and `Wiki/SCHEMA.md` (the rules). Navigation is `Wiki/index.md` first, then the pages. No database, no search index.

The wiki holds the knowledge: entities (people, clients, projects), concepts, sources and comparisons. Ingesting an article adds a raw file, its source page and concept pages; entity pages are kept up by `reflect` and `email-draft`. `Memory/` (the index, daily logs, drafts) sits on top in the same folder.

## Ingest

1. **Save the source** to `Wiki/raw/YYYY-MM-DD-kebab-title.md` (the publication date). Never edit it afterwards; a hook blocks it.
2. **Read it fully.** Tell Cole the 3-5 main takeaways and ask what matters to him (skip this when running unattended).
3. **Read** `SCHEMA.md`, `index.md`, `overview.md`, and the concept pages it touches.
4. **Write the source page** `Wiki/sources/<same-name>.md`: frontmatter (`title, type: source, created, updated, source_url, author, publication_date, tags`), then `## Summary`, `## Key Claims`, `## Concepts Covered`, `## Notable Quotes`, `## Notes`.
5. **Update or create concept pages** from the source page (not from memory): `## Definition`, `## How It Works`, `## Key Points` (cite `[[sources/<source-page>]]`, path-qualified: raw files share the name), `## Related Concepts`, `## Source History`. Links go both ways.
6. **Contradictions:** if the new source disagrees with an existing page, add `contradicted_by: "[[other-page]]"` and `contradiction_note` to BOTH pages. Never resolve it yourself.
7. **Update** `index.md` (one line per new page, the footer counts), `overview.md` if the big picture moved, and append to `log.md`:
   ```
   ## [YYYY-MM-DD] ingest | Source Title
   - Source: raw/<file>
   - Pages created: ...
   - Pages updated: ...
   - Index updated: +N entries
   - Contradictions flagged: N
   ```
8. **Run lint** (below) and fix what it finds.

One source at a time.

## Query

1. Read `index.md`. Pick the pages that answer the question; follow links one hop if needed.
2. Answer with citations: "According to [[concept-page]] ([[sources/<source-page>]])...". Say where the wiki is thin.
3. If the answer is worth keeping, offer to file it as a `comparisons/` or concept page. Log it:
   `## [YYYY-MM-DD] query | "question"` with `- Answer filed as:` and `- Pages referenced:`.

## Lint

```bash
python3 .claude/skills/llm-wiki/scripts/wiki_ops.py lint
```

Reports broken links, missing frontmatter, orphan pages, raw sources with no source page, and every flagged contradiction. Fix the structural issues; list contradictions for Cole. Log it: `## [YYYY-MM-DD] lint | Health check` with `- Issues found / fixed / flagged`.

## Rules

- `raw/` is immutable. Pages are rewritten freely.
- Every page has frontmatter and at least one inbound link.
- Always update `index.md` and `log.md` (append-only).
- New entity pages only after 3+ mentions across sources.
