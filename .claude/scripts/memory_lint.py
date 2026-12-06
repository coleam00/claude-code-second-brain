"""Memory lint: is the memory still well-formed?

Checks structure, not truth (truth is what the review and reflection are for):
  Covers Memory/ plus the wiki pages that keep state (Wiki/entities/, and Wiki/concepts/ pages
  with a ## Current State).
  ERRORS       broken [[links]], state pages missing from the MEMORY.md index, pages without both
               sections, two Current State lines for one key, undated Current State lines
  WARNINGS     orphan pages, Active Items that say they're finished, Current State lines
               untouched for 30+ days, look-alike keys, missing frontmatter
  SUGGESTIONS  Current State lines so long they want their own page

Usage:  python3 .claude/scripts/memory_lint.py [--fix]
Exit 1 when there are errors.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import freshness  # noqa: E402
from shared import CONCEPTS, ENTITIES, MEMORY, ROOT, WIKI, frontmatter, now, read  # noqa: E402

LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:[#|][^\]]*)?\]\]")
TERMINAL_RE = re.compile(r"\b(COMPLETE|COMPLETED|DELIVERED|PUBLISHED|SHIPPED|RESOLVED)\b")
INLINE_CODE_RE = re.compile("`[^`\\n]*`")
STALE_DAYS = 30
INDEX_FILES = ("MEMORY.md", "SOUL.md", "USER.md", "core-memories.md", "HEARTBEAT.md", "REPOSITORIES.md", "email-drafting-rules.md")


def all_pages() -> list[Path]:
    """Memory/ plus the wiki pages that keep state (entities, and concepts with a Current State)."""
    memory = sorted(p for p in MEMORY.rglob("*.md") if ".obsidian" not in p.parts)
    return memory + [p for p in freshness.memory_pages(MEMORY) if p.is_relative_to(WIKI)]


def link_targets() -> set[str]:
    """Every note in the vault a [[link]] can resolve to, by name or by folder path."""
    names = set()
    for base in (MEMORY, WIKI):
        for p in base.rglob("*.md"):
            names.add(p.stem)
            names.add(p.relative_to(base).with_suffix("").as_posix())
            names.add(p.relative_to(ROOT).with_suffix("").as_posix())
    return names


def structured_pages() -> list[Path]:
    return [p for p in freshness.memory_pages(MEMORY) if p.is_relative_to(WIKI)]


def run(fix: bool = False) -> int:
    today = now().date()
    pages = all_pages()
    targets = link_targets()
    errors: list[str] = []
    warnings: list[str] = []
    suggestions: list[str] = []
    inbound: dict[str, int] = {p.stem: 0 for p in pages}
    index_text = read(MEMORY / "MEMORY.md")

    for p in pages:
        rel = p.relative_to(ROOT).as_posix()
        text = INLINE_CODE_RE.sub("", read(p))  # links inside inline code are examples, not links
        for target in LINK_RE.findall(text):
            t = target.strip()
            if t.startswith("NEEDS:"):
                continue
            stem = t.split("/")[-1]
            if t not in targets and stem not in targets:
                errors.append(f"Broken link: [[{t}]] in {rel}")
            elif stem in inbound and stem != p.stem:
                inbound[stem] += 1

    for p in structured_pages():
        rel = p.relative_to(ROOT).as_posix()
        text = read(p)
        if f"[[{p.stem}]]" not in index_text:
            errors.append(f"Missing index entry: {rel} not listed in MEMORY.md")
        if not freshness.has_section(text, "Current State") or not freshness.has_section(text, "Log"):
            errors.append(f"Half-migrated page: {rel} needs both ## Current State and ## Log")
        fm = frontmatter(text)
        missing = [k for k in ("title", "type") if k not in fm]
        if missing:
            warnings.append(f"Missing frontmatter in {rel}: {', '.join(missing)}")
        if inbound.get(p.stem, 0) == 0:
            warnings.append(f"{rel} has 0 inbound links (orphan)")

    for p in freshness.memory_pages(MEMORY):
        rel = p.relative_to(ROOT).as_posix()
        text = read(p)
        for f in freshness.check_page(text, rel, today):
            msg = f"{rel}:{f.line} {f.message}"
            {"error": errors, "warn": warnings, "info": suggestions}[f.level].append(msg)
        if p.parent == CONCEPTS:
            continue  # how-I-work pages hold standing rules; age alone does not make a rule stale
        stale = [e for e in freshness.current_state(text, today) if e.key and e.date and (today - e.date).days >= STALE_DAYS]
        if stale:
            ex = ", ".join(f'"{e.key}" ({(today - e.date).days}d)' for e in stale[:3])
            warnings.append(f"{rel}: {len(stale)} Current State entries untouched {STALE_DAYS}d+ - archive candidates. e.g. {ex}")

    active = re.search(r"^## Active Items[ \t]*\n(.*?)(?=^## |\Z)", index_text, re.S | re.M)
    if active:
        for line in active.group(1).splitlines():
            if line.startswith("- ") and TERMINAL_RE.search(line):
                warnings.append(f"Active item declares itself finished: {line[2:92]}")

    fixed = 0
    if fix:
        for msg in list(errors):
            m = re.match(r"Missing index entry: Wiki/(entities|concepts)/(.+)\.md", msg)
            if not m:
                continue
            heading = "## Wiki Pages: Entities" if m.group(1) == "entities" else "## Wiki Pages: How I Work"
            page = WIKI / m.group(1) / f"{m.group(2)}.md"
            title = frontmatter(read(page)).get("title", m.group(2)).strip("\"'")
            text = read(MEMORY / "MEMORY.md")
            sec = re.search(rf"^{re.escape(heading)}[ \t]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
            if not sec:
                continue
            insert_at = sec.end(1)
            body = sec.group(1).rstrip("\n")
            new_body = body + f"\n- [[{m.group(2)}]] - {title}\n\n"
            text = text[: sec.start(1)] + new_body + text[insert_at:]
            (MEMORY / "MEMORY.md").write_text(text, encoding="utf-8", newline="\n")
            errors.remove(msg)
            print(f"Fixed: Added [[{m.group(2)}]] to MEMORY.md {heading[3:]}")
            fixed += 1

    print(f"Memory Lint Report ({today.isoformat()})")
    print("=" * 40)
    n_concepts = sum(1 for p in structured_pages() if p.parent == CONCEPTS)
    print(f"Pages checked: {len(pages)}  (wiki entities: {len(list(ENTITIES.glob('*.md')))}, how-I-work concepts: {n_concepts}, daily logs: {len(list((MEMORY / 'daily').glob('*.md')))})")
    for title, items, mark in (("ERRORS (must fix)", errors, "!"), ("WARNINGS (should review)", warnings, "*"), ("SUGGESTIONS", suggestions, ">")):
        print(f"\n{title}:")
        print("\n".join(f"  {mark} {i}" for i in items) if items else "  none")
    print(f"\nSummary: {len(errors)} errors, {len(warnings)} warnings, {len(suggestions)} suggestions" + (f", {fixed} fixed" if fixed else ""))
    return 1 if errors else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fix", action="store_true")
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(run(ap.parse_args().fix))
