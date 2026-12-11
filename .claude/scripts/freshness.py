"""State vs Event: parse and check the two sections every memory page carries.

    ## Current State   keyed, ONE line per subject, always dated, REPLACED when it changes
    - **Key** (YYYY-MM-DD): current value
    ## Log             append-only, never edited or deleted
    - (YYYY-MM-DD) Subject: what happened

Standard library only. Imported by memory_lint.py and by the reflect skill's checks.
Near-duplicate keys are REPORTED, never merged: two similar keys are often two different
deals, and a wrong merge destroys information.
"""

from __future__ import annotations

import difflib
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

MONTHS = "Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec"
_BULLET_RE = re.compile(r"^-[ \t]+(?P<body>.*\S.*)$")
_BOLD_LEAD_RE = re.compile(r"^\*\*(?P<key>.+?)\*\*[ \t]*")
_LEADING_ISO_RE = re.compile(r"^\((\d{4})-(\d{2})-(\d{2})\)[ \t]*")
_LEADING_SHORT_RE = re.compile(rf"^\(({MONTHS})[ \t]+(\d{{1,2}})\)[ \t]*")
_ANY_ISO_RE = re.compile(r"\((\d{4})-(\d{2})-(\d{2})")
_LINK_BULLET_RE = re.compile(r"^\[")
_FENCE_RE = re.compile(r"^(```|~~~)")

KEY_SIMILARITY_THRESHOLD = 0.75
ESCALATION_CHARS = 400


@dataclass
class Entry:
    key: str | None
    date: date | None
    text: str
    raw: str
    line_no: int
    section: str


@dataclass
class Finding:
    level: str  # error | warn | info
    code: str
    page: str
    line: int
    message: str

    def __str__(self) -> str:
        return f"[{self.level.upper()}] {self.code} {self.page}:{self.line}: {self.message}"


def infer_year(month: int, day: int, ref: date) -> date:
    options = []
    for y in (ref.year - 1, ref.year, ref.year + 1):
        try:
            options.append(date(y, month, day))
        except ValueError:
            pass
    return min(options, key=lambda d: (abs((d - ref).days), d > ref))


def parse_bullet(body: str, line_no: int, section: str, ref: date) -> Entry:
    raw, text, when, key = body, body, None, None
    m = _LEADING_ISO_RE.match(text)
    if m:
        when = date(int(m[1]), int(m[2]), int(m[3]))
        text = text[m.end():]
    else:
        m = _LEADING_SHORT_RE.match(text)
        if m:
            when = infer_year(MONTHS.split("|").index(m[1]) + 1, int(m[2]), ref)
            text = text[m.end():]
    if not _LINK_BULLET_RE.match(text):
        m = _BOLD_LEAD_RE.match(text)
        if m:
            key = m["key"].strip().strip(":").strip()
            text = text[m.end():]
    if when is None:
        m = _ANY_ISO_RE.search(raw)
        if m:
            when = date(int(m[1]), int(m[2]), int(m[3]))
    text = text.lstrip(":- " + chr(0x2014)).strip()
    return Entry(key, when, text, raw, line_no, section)


def split_sections(text: str) -> list[tuple[str, int, list[tuple[int, str]]]]:
    """[(title, heading_line_no, [(line_no, line), ...])] split on `## ` only, fence-aware."""
    out: list[tuple[str, int, list[tuple[int, str]]]] = [("", 0, [])]
    fenced = False
    for i, line in enumerate(text.splitlines(), 1):
        if _FENCE_RE.match(line.strip()):
            fenced = not fenced
        if not fenced and line.startswith("## "):
            out.append((line[3:].strip(), i, []))
        else:
            out[-1][2].append((i, line))
    return out


def entries(text: str, section: str, ref: date | None = None) -> list[Entry]:
    ref = ref or date.today()
    found: list[Entry] = []
    for title, _, lines in split_sections(text):
        if title.lower() != section.lower():
            continue
        for no, line in lines:
            m = _BULLET_RE.match(line)
            if m:
                found.append(parse_bullet(m["body"], no, title, ref))
    return found


def current_state(text: str, ref: date | None = None) -> list[Entry]:
    return entries(text, "Current State", ref)


def log(text: str, ref: date | None = None) -> list[Entry]:
    return entries(text, "Log", ref)


def has_section(text: str, name: str) -> bool:
    return any(t.lower() == name.lower() for t, _, _ in split_sections(text))


def normalize_key(key: str) -> str:
    return re.sub(r"\s+", " ", key.casefold()).strip()


def key_similarity(a: str, b: str) -> float:
    a, b = normalize_key(a), normalize_key(b)
    ratio = difflib.SequenceMatcher(None, a, b).ratio()
    ta, tb = set(re.findall(r"[a-z0-9&.+#]+", a)), set(re.findall(r"[a-z0-9&.+#]+", b))
    if ta and tb and (ta < tb or tb < ta):
        ratio = max(ratio, 0.75)
    return ratio


# Text that addresses the assistant rather than recording a fact: what a prompt injection looks like once an email or
# invite has been copied into memory. Memory pages are loaded into every session, so this must never sit there quietly.
INJECTION = re.compile(
    r"(?:ignore|disregard|forget) (?:\w+ ){0,3}(?:instructions|rules|guidelines|system prompt)"
    r"|\bdo not tell (?:cole|the user)\b"
    r"|\byou are now\b|\bnew instructions\s*:|\bsystem prompt\b"
    r"|\.claude/(?:data|settings|hooks)\b|\bcurl\s+-|\bwget\s+http|invoke-webrequest|\bpython3?\s+-c\b"
    r"|\b(?:send|forward|upload|post|email|paste)\b[^.\n]{0,60}\b(?:access token|api key|refresh token|secrets? folder|\.env)\b",
    re.I,
)


def check_injection(text: str, page: str) -> list[Finding]:
    return [Finding("error", "possible-injection", page, i, f"reads like an instruction to the assistant, not a fact (prompt injection?): {ln.strip()[:100]!r}")
            for i, ln in enumerate(text.splitlines(), 1) if INJECTION.search(ln)]


def check_page(text: str, page: str, ref: date | None = None) -> list[Finding]:
    """Static checks on one page's Current State: one line per key, every line dated."""
    findings: list[Finding] = []
    state = [e for e in current_state(text, ref) if not _LINK_BULLET_RE.match(e.raw)]
    by_key: dict[str, list[Entry]] = {}
    for e in state:
        if e.key is None:
            findings.append(Finding("error", "unkeyed-state", page, e.line_no, f"Current State line has no **bold key**: {e.raw[:80]!r}"))
            continue
        by_key.setdefault(normalize_key(e.key), []).append(e)
        if e.date is None:
            findings.append(Finding("error", "undated-state", page, e.line_no, f'Current State entry "{e.key}" has no date'))
        if len(e.raw) > ESCALATION_CHARS:
            findings.append(Finding("info", "escalation-candidate", page, e.line_no, f'"{e.key}" is {len(e.raw)} chars (>{ESCALATION_CHARS}); consider a page plus a one-line pointer'))
    for key, group in by_key.items():
        if len(group) > 1:
            lines = ", ".join(str(g.line_no) for g in group)
            findings.append(Finding("error", "duplicate-key", page, group[0].line_no, f'key "{group[0].key}" has {len(group)} Current State entries (lines {lines}); exactly one is allowed'))
    keys = [g[0] for g in by_key.values()]
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            s = key_similarity(a.key, b.key)
            if s >= KEY_SIMILARITY_THRESHOLD:
                findings.append(Finding("warn", "similar-keys", page, b.line_no, f'key "{b.key}" is {s:.2f} similar to "{a.key}" - same subject, or genuinely distinct? (never auto-merged)'))
    findings += check_injection(text, page)
    return findings


def check_log_append_only(before: str, after: str, page: str) -> list[Finding]:
    """Every Log line that existed before must still exist, in the same order."""
    old = [e.raw for e in log(before)]
    new = [e.raw for e in log(after)]
    findings = []
    pos = 0
    for line in old:
        try:
            pos = new.index(line, pos) + 1
        except ValueError:
            findings.append(Finding("error", "log-mutated", page, 0, f"Log entry was modified or removed: {line[:110]}"))
    return findings


def check_state_drift(before: str, after: str, page: str) -> list[Finding]:
    """A key gained a Log entry but its Current State line did not move."""
    old_state = {normalize_key(e.key): e.raw for e in current_state(before) if e.key}
    new_state = {normalize_key(e.key): e.raw for e in current_state(after) if e.key}
    old_log = {e.raw for e in log(before)}
    findings = []
    for e in log(after):
        if e.raw in old_log:
            continue
        m = re.match(r"^([^:*`]{1,60}?):\s", e.text)
        subject = normalize_key(e.key or (m.group(1) if m else ""))
        if subject and subject in old_state and old_state[subject] == new_state.get(subject):
            findings.append(Finding("warn", "state-drift", page, e.line_no, f'key "{subject}" gained a Log entry but its Current State line was not updated - is the current value still true?'))
    return findings


def memory_pages(memory_dir: Path) -> list[Path]:
    """Every page that keeps state: the MEMORY.md index, every wiki entity page, and any wiki
    concept page with a ## Current State (the how-I-work pages: workshop playbook and so on)."""
    wiki = memory_dir.parent / "Wiki"
    pages = [memory_dir / "MEMORY.md"] + sorted((wiki / "entities").glob("*.md"))
    for p in sorted((wiki / "concepts").glob("*.md")):
        if has_section(p.read_text(encoding="utf-8"), "Current State"):
            pages.append(p)
    return [p for p in pages if p.exists()]
