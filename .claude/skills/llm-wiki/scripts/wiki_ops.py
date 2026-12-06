"""Deterministic wiki checks. The agent does the writing; this does the counting.

    python3 .claude/skills/llm-wiki/scripts/wiki_ops.py stats
    python3 .claude/skills/llm-wiki/scripts/wiki_ops.py lint
    python3 .claude/skills/llm-wiki/scripts/wiki_ops.py validate concepts/retrieval.md
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
WIKI = ROOT / "Wiki"
MEMORY = ROOT / "Memory"
LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:[#|][^\]]*)?\]\]")
REQUIRED = ("title", "type", "created", "updated")
FOLDERS = ("entities", "concepts", "sources", "comparisons")


def pages() -> list[Path]:
    out = [WIKI / "overview.md"] if (WIKI / "overview.md").exists() else []
    for f in FOLDERS:
        out += sorted((WIKI / f).glob("*.md"))
    return out


def fm(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    return dict(re.findall(r"^([A-Za-z_]+):\s*(.*)$", text[3:end], re.M)) if end != -1 else {}


def vault_names() -> set[str]:
    """Wiki pages can link to Memory notes too (a daily log, a sent draft), so resolve against the whole vault."""
    names = {p.stem for p in pages()} | {"index", "log", "overview", "SCHEMA"}
    names |= {p.stem for p in MEMORY.rglob("*.md")}
    return names


def stats() -> int:
    for f in FOLDERS:
        print(f"{f:12} {len(list((WIKI / f).glob('*.md')))}")
    print(f"{'raw':12} {len(list((WIKI / 'raw').glob('*.md')))}")
    last = re.findall(r"^## \[(\d{4}-\d{2}-\d{2})\] ingest", (WIKI / "log.md").read_text(encoding="utf-8"), re.M)
    print(f"last ingest  {last[-1] if last else 'never'}")
    return 0


def check(page: Path, names: set[str], inbound: dict[str, int]) -> list[str]:
    rel = page.relative_to(WIKI).as_posix()
    text = page.read_text(encoding="utf-8")
    meta = fm(text)
    issues = []
    missing = [k for k in REQUIRED if k not in meta]
    if missing:
        issues.append(f"MISSING FRONTMATTER  {rel}: {', '.join(missing)}")
    for target in LINK_RE.findall(re.sub("`[^`\\n]*`", "", text)):
        t = target.strip().split("/")[-1]
        if t not in names:
            issues.append(f"BROKEN LINK          {rel}: [[{target}]]")
        elif t != page.stem:
            inbound[t] = inbound.get(t, 0) + 1
    return issues


def lint() -> int:
    all_pages = pages()
    names = vault_names()
    inbound: dict[str, int] = {}
    issues: list[str] = []
    for p in all_pages:
        issues += check(p, names, inbound)
    index_text = (WIKI / "index.md").read_text(encoding="utf-8")
    for t in LINK_RE.findall(index_text):
        inbound[t.strip().split("/")[-1]] = inbound.get(t.strip().split("/")[-1], 0) + 1
    for m in MEMORY.rglob("*.md"):  # MEMORY.md and the logs point into the wiki
        for t in LINK_RE.findall(m.read_text(encoding="utf-8")):
            stem = t.strip().split("/")[-1]
            inbound[stem] = inbound.get(stem, 0) + 1
    for p in all_pages:
        if p.stem != "overview" and inbound.get(p.stem, 0) == 0:
            issues.append(f"ORPHAN PAGE          {p.relative_to(WIKI).as_posix()}: no inbound links")
    for raw in sorted((WIKI / "raw").glob("*.md")):
        if not (WIKI / "sources" / raw.name).exists():
            issues.append(f"UNPROCESSED SOURCE   raw/{raw.name}: no sources/ page")
    flagged = []
    for p in all_pages:
        meta = fm(p.read_text(encoding="utf-8"))
        if "contradicted_by" in meta:
            flagged.append(f"CONTRADICTION        {p.relative_to(WIKI).as_posix()} <-> {meta['contradicted_by']}: {meta.get('contradiction_note', '').strip(chr(34))}")
    print(f"Wiki lint: {len(all_pages)} pages, {len(list((WIKI / 'raw').glob('*.md')))} raw sources")
    print("\n".join(issues) if issues else "No structural issues.")
    if flagged:
        print(f"\nFlagged for Cole ({len(flagged)}; never resolved automatically):")
        print("\n".join(flagged))
    return 1 if issues else 0


def validate(rel: str) -> int:
    p = WIKI / rel
    issues = check(p, vault_names(), {})
    print("\n".join(issues) if issues else f"{rel}: OK")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1] if len(sys.argv) > 1 else "lint"
    if cmd not in ("stats", "lint") and len(sys.argv) < 3:
        raise SystemExit(__doc__)
    raise SystemExit({"stats": stats, "lint": lint}.get(cmd, lambda: validate(sys.argv[2]))())
