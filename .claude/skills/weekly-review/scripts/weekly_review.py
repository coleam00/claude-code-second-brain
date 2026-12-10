"""Weekly review: what changed in the second brain this week, and what looks wrong.

    python3 .claude/skills/weekly-review/scripts/weekly_review.py collect [--week YYYY-MM-DD] [--today YYYY-MM-DD]
    python3 .claude/skills/weekly-review/scripts/weekly_review.py render  [--week YYYY-MM-DD] [--today YYYY-MM-DD]

collect  reads this week's daily logs, MEMORY.md, every page that keeps state (entities and
         how-I-work concepts) and Wiki/log.md, and writes reviews/<monday>_weekly-review.json:
           contradictions  Current State lines that newer evidence may contradict   (to judge)
           overdue         Active Items past their due date with no log showing done  (to judge)
           days            days with two or more commitments; overlapping times are clashes
           changes         what each page changed this week, with a count per client page
           wiki            what was added to the wiki and when, plus wiki log problems
         Verdicts and notes already in the JSON are kept when it is collected again.
render   turns that JSON into reviews/<monday>_weekly-review.html (problems first).

The week runs Monday to Sunday and contains --week (default: today). Standard library only.
The review reports; it never changes a page. Fixing stale lines is the reflect skill's job.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import freshness  # noqa: E402
from shared import DAILY, ENTITIES, MEMORY, ROOT, WIKI, frontmatter, now, read  # noqa: E402

REVIEWS = ROOT / "reviews"
VAULT = ROOT.name
LOOKAHEAD_DAYS = 21
WAITING_DAYS = 7

DAYS = "Mon|Tue|Wed|Thu|Fri|Sat|Sun"
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
NUM_DATE_RE = re.compile(rf"\b(?:(?:{DAYS})[a-z]*\.?,?\s+)?(\d{{1,2}})/(\d{{1,2}})\b(?!/)")
NAME_DATE_RE = re.compile(rf"\b(?:(?:{DAYS})[a-z]*\.?,?\s+)?(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(\d{{1,2}})\b(?!:)")
RANGE_JOIN_RE = re.compile(r"^\s*(?:-|to|through|until)\s*$")
MER = r"([AaPp]\.?[Mm]\.?)"
TIME_RANGE_RE = re.compile(rf"\b(\d{{1,2}})(?::(\d{{2}}))?\s*{MER}?\s*(?:-|to)\s*(\d{{1,2}})(?::(\d{{2}}))?\s*{MER}?(?![\d/])")
TIME_ONE_RE = re.compile(rf"\b(\d{{1,2}})(?::(\d{{2}}))?\s*{MER}?(?![\d/])")
DEADLINE_RE = re.compile(r"\b(due|by|before|deadline|target|until)\b[^.;]{0,12}$", re.I)
CHANGE_RE = re.compile(
    r"\b(move[ds]?|moving|reschedul\w*|chang\w*|instead|cancel\w*|push(?:ed|ing)?|postpon\w*|delay\w*|"
    r"slip\w*|no longer|can't|cannot|won't|switch\w*|new date|new dates|replac\w*|shift\w*)\b",
    re.I,
)
DONE_RE = re.compile(r"\b(sent|send|posted|published|done|reviewed|picked|delivered|shipped|finished|replied|uploaded|tagged|completed|signed)\b", re.I)
LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:[#|][^\]]*)?\]\]")
TARGET_RE = re.compile(r"->\s*\[\[([^\]|#]+)")
SUPERSEDED_RE = re.compile(r"Superseded[^:]*verbatim:\s*\*\*(.+?)\*\*\s*\((\d{4}-\d{2}-\d{2})\):?\s*(.*)$")
WIKI_ENTRY_RE = re.compile(r"^## \[(\d{4}-\d{2}-\d{2})\]\s*(\w+)\s*\|\s*(.+?)\s*$")
STOP = set(
    "the and for with from that this into have will been about their them they what when then than also only "
    "just more most some very each over after before send post pick review edit wants want needs need "
    "week today line page note notes item items day days done next".split()
)


# ---------- small helpers ----------

def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def ref(path: str, line: int, text: str, when: date | None = None, **extra) -> dict:
    out = {"path": path, "line": line, "text": text.strip()}
    if when:
        out["date"] = when.isoformat()
    out.update(extra)
    return out


def words(text: str) -> set[str]:
    out = set()
    for w in re.findall(r"[a-z][a-z0-9]+", LINK_RE.sub(lambda m: m.group(1).replace("-", " "), text.lower())):
        if len(w) >= 4 and w not in STOP:
            out.add(w[:-1] if w.endswith("s") and len(w) > 4 else w)
    return out


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60]


def week_bounds(d: date) -> tuple[date, date]:
    start = d - timedelta(days=d.weekday())
    return start, start + timedelta(days=6)


def find_dates(text: str, ref_day: date) -> list[tuple[date, int, int]]:
    """Every M/D or 'Mon D' date in the text, with its span. Year inferred nearest to ref_day."""
    found = []
    for rx, named in ((NUM_DATE_RE, False), (NAME_DATE_RE, True)):
        for m in rx.finditer(text):
            try:
                mon = MONTHS.index(m.group(1).lower()[:3]) + 1 if named else int(m.group(1))
                day = int(m.group(2))
                if not (1 <= mon <= 12 and 1 <= day <= 31):
                    continue
                found.append((freshness.infer_year(mon, day, ref_day), m.start(), m.end()))
            except ValueError:
                continue
    found.sort(key=lambda t: t[1])
    out: list[tuple[date, int, int]] = []
    for f in found:  # drop overlaps (a number inside a longer match)
        if out and f[1] < out[-1][2]:
            continue
        out.append(f)
    return out


def to_minutes(h: int, m: int, mer: str | None) -> int:
    if mer:
        pm = mer.lower().startswith("p")
        if pm and h < 12:
            h += 12
        if not pm and h == 12:
            h = 0
    elif 1 <= h <= 7:
        h += 12
    return h * 60 + m


def find_time(segment: str) -> tuple[int, int] | None:
    """First time or time range in the segment, as (start, end) minutes since midnight."""
    m = TIME_RANGE_RE.search(segment)
    if m:
        h1, m1, mer1, h2, m2, mer2 = m.groups()
        h1, h2, m1, m2 = int(h1), int(h2), int(m1 or 0), int(m2 or 0)
        if h1 <= 12 and h2 <= 12 and m1 < 60 and m2 < 60 and (m1 or m2 or mer1 or mer2 or (h1 != h2)):
            end = to_minutes(h2, m2, mer2)
            start = to_minutes(h1, m1, mer1 or mer2)
            if start >= end:
                start = to_minutes(h1, m1, "am")
            if start < end:
                return start, end
    for m in TIME_ONE_RE.finditer(segment):
        h, mi, mer = int(m.group(1)), m.group(2), m.group(3)
        if (mi or mer) and h <= 12 and int(mi or 0) < 60:
            start = to_minutes(h, int(mi or 0), mer)
            return start, start + 60
    return None


def clause(text: str, start: int, end: int) -> str:
    left = max(text.rfind(". ", 0, start), text.rfind("; ", 0, start), text.rfind(": ", 0, start))
    rights = [i for i in (text.find(". ", end), text.find("; ", end)) if i != -1]
    right = min(rights) if rights else len(text)
    out = text[left + 2 if left != -1 else 0 : right].strip().rstrip(".")
    return out if len(out) <= 140 else out[:137] + "..."


def fmt_day(d: date) -> str:
    return f"{d.strftime('%a %b')} {d.day}"


def fmt_time(m: int) -> str:
    h, mi = divmod(m, 60)
    suffix = "AM" if h < 12 else "PM"
    h = h % 12 or 12
    return f"{h}:{mi:02d} {suffix}" if mi else f"{h} {suffix}"


# ---------- reading the vault ----------

class Vault:
    def __init__(self, today: date, week_start: date, week_end: date):
        self.today, self.week_start, self.week_end = today, week_start, week_end
        self.state_pages = freshness.memory_pages(MEMORY)
        self.notes = {}
        for base in (MEMORY, WIKI):
            for p in base.rglob("*.md"):
                self.notes.setdefault(p.stem, rel(p))
        self.meta = {p.stem: frontmatter(read(p)) for p in self.state_pages}
        self.titles = {stem: m.get("title", stem).strip("\"'") for stem, m in self.meta.items()}
        self.daily = self._daily_bullets()

    def in_week(self, d: date | None) -> bool:
        return d is not None and self.week_start <= d <= self.week_end

    def _daily_bullets(self) -> list[dict]:
        out = []
        for p in sorted(DAILY.glob("*.md")):
            try:
                day = date.fromisoformat(p.stem)
            except ValueError:
                continue
            if not (self.week_start <= day <= min(self.week_end, self.today)):
                continue
            section, block = "", 0
            for i, line in enumerate(read(p).splitlines(), 1):
                if line.startswith("### "):
                    section = re.sub(r"\s*\(\d{1,2}:\d{2}\)\s*$", "", line[4:]).strip()
                    block = i
                elif line.startswith("- "):
                    out.append({"date": day, "path": rel(p), "line": i, "text": line[2:].strip(), "section": section, "block": block})
        return out

    def owner(self, page: Path, raw: str) -> str:
        if page.name == "MEMORY.md":
            m = TARGET_RE.search(raw)
            return m.group(1).strip() if m else "MEMORY"
        return page.stem

    def aliases(self, stem: str) -> list[str]:
        generic = {"the", "software", "factory", "community", "labs", "analytics", "console", "tutor", "workflow", "workshop", "content"}
        title = self.titles.get(stem, stem)
        out = {f"[[{stem}]]", stem.replace("-", " "), title.lower()}
        first = title.split()[0].lower() if title.split() else ""
        if len(first) >= 4 and first not in generic:
            out.add(first)
        return [a for a in out if a]

    def mentions(self, text: str, stem: str) -> bool:
        low = text.lower()
        return any(re.search(rf"(?<![a-z]){re.escape(a)}(?![a-z])", low) for a in self.aliases(stem))

    def about(self, bullet: dict, stem: str) -> bool:
        """The bullet names the page, or another bullet in the same session block does."""
        if self.mentions(bullet["text"], stem):
            return True
        block = [b for b in self.daily if b["path"] == bullet["path"] and b["block"] == bullet["block"]]
        return any(self.mentions(b["text"], stem) for b in block)


# ---------- the checks ----------

def check_contradictions(v: Vault) -> list[dict]:
    out = []
    for page in v.state_pages:
        text = read(page)
        path = rel(page)
        logs = freshness.log(text, v.today)
        for e in freshness.current_state(text, v.today):
            if not e.key or not e.date or e.raw.startswith("["):
                continue
            owner = v.owner(page, e.raw)
            key_words = words(e.key)
            line_dates = {d for d, _, _ in find_dates(f"{e.key} {e.text}", e.date)}
            evidence = []
            candidates = [
                (b["date"], b["path"], b["line"], b["text"]) for b in v.daily
                if b["section"].lower() != "reflection" and v.about(b, owner)
            ]
            owner_page = ENTITIES / f"{owner}.md" if (ENTITIES / f"{owner}.md").exists() else (WIKI / "concepts" / f"{owner}.md")
            if owner_page.exists():
                for le in freshness.log(read(owner_page), v.today):
                    if "superseded" not in le.raw.lower():
                        candidates.append((le.date, rel(owner_page), le.line_no, le.raw))
            if owner_page != page:
                for le in logs:
                    if "superseded" not in le.raw.lower():
                        candidates.append((le.date, path, le.line_no, le.raw))
            seen = set()
            for when, epath, eline, etext in candidates:
                if not when or when <= e.date or (epath, eline) in seen:
                    continue
                if not (key_words & words(etext)):
                    continue
                new_dates = [d for d, _, _ in find_dates(etext, when) if d not in line_dates and d > when - timedelta(days=1)]
                signal = CHANGE_RE.search(etext)
                if not signal:  # a new date alone is usually a different subject; a change word is required
                    continue
                seen.add((epath, eline))
                why = []
                if signal:
                    why.append(f'says "{signal.group(0)}"')
                if new_dates:
                    why.append("dates not on the line: " + ", ".join(fmt_day(d) for d in new_dates[:3]))
                evidence.append(ref(epath, eline, etext, when, why="; ".join(why)))
            if evidence:
                evidence.sort(key=lambda r: r["date"], reverse=True)
                out.append({
                    "id": f"cs:{path}:{slug(e.key)}",
                    "page": path, "owner": owner, "key": e.key, "dated": e.date.isoformat(),
                    "source": ref(path, e.line_no, e.raw, e.date),
                    "evidence": evidence[:6],
                    "verdict": None, "note": "",
                })
    return out


def active_items(v: Vault) -> list[dict]:
    text = read(MEMORY / "MEMORY.md")
    items, in_active, sub = [], False, ""
    for i, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "):
            in_active = line[3:].strip().lower() == "active items"
            continue
        if not in_active:
            continue
        if line.startswith("### "):
            sub = line[4:].strip()
            continue
        if not line.startswith("- "):
            continue
        e = freshness.parse_bullet(line[2:], i, "Active Items", v.today)
        due = None
        m = re.search(r"\bdue\b(.*)$", e.text, re.I)
        if m:
            ds = find_dates(m.group(1), e.date or v.today)
            due = ds[0][0] if ds else None
        t = TARGET_RE.search(line)
        items.append({
            "line": i, "raw": line[2:], "section": sub, "added": e.date, "summary": e.key or e.text[:80],
            "text": e.text, "due": due, "owner": t.group(1).strip() if t else None,
        })
    return items


def check_overdue(v: Vault, items: list[dict]) -> tuple[list[dict], list[dict]]:
    overdue, waiting = [], []
    for it in items:
        if it["due"] and it["due"] < v.today:
            owner_words = words(" ".join(v.aliases(it["owner"]))) if it["owner"] else set()
            key_words = words(it["summary"]) - owner_words
            since = it["added"] or v.week_start
            pool = [(b["date"], b["path"], b["line"], b["text"]) for b in v.daily if b["section"].lower() != "reflection"]
            owner_page = ENTITIES / f"{it['owner']}.md" if it["owner"] else None
            if owner_page and owner_page.exists():
                pool += [(le.date, rel(owner_page), le.line_no, le.raw) for le in freshness.log(read(owner_page), v.today)]
            evidence = []
            for when, p, ln, t in pool:
                if not when or when < since:
                    continue
                shared = key_words & words(t)
                if len(shared) >= 2 and DONE_RE.search(t):
                    evidence.append(ref(p, ln, t, when, why="shares: " + ", ".join(sorted(shared))))
            overdue.append({
                "id": f"ai:{slug(it['summary'])}",
                "summary": it["summary"], "section": it["section"], "owner": it["owner"],
                "due": it["due"].isoformat(), "added": it["added"].isoformat() if it["added"] else None,
                "days_late": (v.today - it["due"]).days,
                "source": ref("Memory/MEMORY.md", it["line"], it["raw"]),
                "evidence": evidence[:6], "verdict": None, "note": "",
            })
        elif it["section"].lower().startswith("waiting") and not it["due"] and it["added"] and (v.today - it["added"]).days > WAITING_DAYS:
            waiting.append({"summary": it["summary"], "added": it["added"].isoformat(),
                            "days": (v.today - it["added"]).days, "source": ref("Memory/MEMORY.md", it["line"], it["raw"])})
    return overdue, waiting


def commitments_from(text: str, base: date, owner: str, label: str, source: dict, source_id: str, v: Vault) -> list[dict]:
    dates = find_dates(text, base)
    out = []
    i = 0
    while i < len(dates):
        d, s, e = dates[i]
        group = [(d, s, e)]
        while i + 1 < len(dates) and RANGE_JOIN_RE.match(text[group[-1][2]: dates[i + 1][1]]):
            i += 1
            group.append(dates[i])
        last_end = group[-1][2]
        nxt = dates[i + 1][1] if i + 1 < len(dates) else len(text)
        segment = text[last_end: min(nxt, last_end + 50)]
        segment = re.split(r"[.;]\s", segment)[0]
        when = find_time(segment)
        kind = "deadline" if DEADLINE_RE.search(text[max(0, s - 30): s]) else "event"
        first, last = group[0][0], group[-1][0]
        span = [first + timedelta(days=k) for k in range((last - first).days + 1)] if 0 <= (last - first).days <= 7 else [g[0] for g in group]
        for day in span:
            if v.today <= day <= v.today + timedelta(days=LOOKAHEAD_DAYS):
                out.append({
                    "date": day.isoformat(), "owner": owner, "label": label, "kind": kind,
                    "snippet": clause(text, s, last_end),
                    "start": when[0] if when else None, "end": when[1] if when else None,
                    "sources": [source], "source_ids": [source_id],
                })
        i += 1
    return out


def check_days(v: Vault, items: list[dict]) -> list[dict]:
    raw: list[dict] = []
    for page in v.state_pages:
        text, path = read(page), rel(page)
        for e in freshness.current_state(text, v.today):
            if not e.key or e.raw.startswith("["):
                continue
            owner = v.owner(page, e.raw)
            label = f"{v.titles.get(owner, owner)}: {e.key}" if page.name != "MEMORY.md" else e.key
            body = re.sub(r"\s*->\s*\[\[[^\]]+\]\]\s*$", "", f"{e.key}: {e.text}")
            raw += commitments_from(body, e.date or v.today, owner, label, ref(path, e.line_no, e.raw), f"{path}:{e.line_no}", v)
    for it in items:  # an Active Item commits Cole to its due date; other dates in it describe something else
        if it["due"] and v.today <= it["due"] <= v.today + timedelta(days=LOOKAHEAD_DAYS):
            raw.append({"date": it["due"].isoformat(), "owner": it["owner"] or "MEMORY", "label": it["summary"], "kind": "deadline",
                        "snippet": f"Active item, due {fmt_day(it['due'])}", "start": None, "end": None,
                        "sources": [ref("Memory/MEMORY.md", it["line"], it["raw"])], "source_ids": [f"Memory/MEMORY.md:{it['line']}"]})

    def same(a: dict, b: dict) -> bool:
        if a["kind"] != b["kind"]:
            return False
        if a["start"] is not None and b["start"] is not None and a["start"] != b["start"]:
            return False
        if a["owner"] == b["owner"]:
            return True
        return len(words(f"{a['label']} {a['snippet']}") & words(f"{b['label']} {b['snippet']}")) >= 2

    by_day: dict[str, list[dict]] = {}
    for c in raw:
        bucket = by_day.setdefault(c["date"], [])
        twin = next((b for b in bucket if same(b, c)), None)
        if twin:
            twin["sources"] += [s for s in c["sources"] if s not in twin["sources"]]
            twin["source_ids"] += [s for s in c["source_ids"] if s not in twin["source_ids"]]
            if twin["start"] is None and c["start"] is not None:
                twin["start"], twin["end"], twin["snippet"] = c["start"], c["end"], c["snippet"]
            elif c["end"] and twin["start"] == c["start"] and (twin["end"] or 0) < c["end"]:
                twin["end"] = c["end"]
            if twin["sources"][0]["path"].endswith("MEMORY.md") and not c["sources"][0]["path"].endswith("MEMORY.md"):
                twin["label"] = c["label"]
        else:
            bucket.append(c)

    days = []
    for day in sorted(by_day):
        cs = sorted(by_day[day], key=lambda c: (c["start"] is None, c["start"] or 0, c["kind"]))
        if len(cs) < 2:
            continue
        clashes = []
        for a in range(len(cs)):
            for b in range(a + 1, len(cs)):
                x, y = cs[a], cs[b]
                if x["start"] is not None and y["start"] is not None and x["start"] < y["end"] and y["start"] < x["end"]:
                    clashes.append([a, b])
        days.append({"id": f"day:{day}", "date": day, "items": cs, "clashes": clashes, "verdict": None, "note": ""})
    return days


def check_changes(v: Vault) -> dict:
    pages, clients = [], []
    for page in v.state_pages:
        text, path = read(page), rel(page)
        state = {freshness.normalize_key(e.key): e for e in freshness.current_state(text, v.today) if e.key}
        events, changes, fresh, changed_keys = [], [], [], set()
        for le in freshness.log(text, v.today):
            if not v.in_week(le.date):
                continue
            m = SUPERSEDED_RE.search(le.raw)
            if m:
                k = freshness.normalize_key(m.group(1))
                now_e = state.get(k)
                changed_keys.add(k)
                changes.append({"key": m.group(1), "was": m.group(3), "was_dated": m.group(2), "when": le.date.isoformat(),
                                "now": now_e.text if now_e else None, "now_dated": now_e.date.isoformat() if now_e and now_e.date else None,
                                "source": ref(path, le.line_no, le.raw, le.date),
                                "now_source": ref(path, now_e.line_no, now_e.raw) if now_e else None})
            else:
                events.append(ref(path, le.line_no, le.raw, le.date))
        for k, e in state.items():
            if v.in_week(e.date) and k not in changed_keys:
                fresh.append(ref(path, e.line_no, e.raw, e.date, key=e.key))
                changed_keys.add(k)
        meta = v.meta.get(page.stem, {})
        entry = {"page": path, "stem": page.stem, "title": v.titles.get(page.stem, page.stem),
                 "category": meta.get("category", meta.get("type", "index")).strip("\"'"),
                 "events": events, "state_changes": changes, "fresh_state": fresh}
        if events or changes or fresh:
            pages.append(entry)
        if meta.get("category", "").strip("\"'") == "client":
            contacts = [s for s in LINK_RE.findall(meta_related(page)) if v.meta.get(s, {}).get("category", "").strip("\"'") == "person"]
            mentions = [b for b in v.daily if v.mentions(b["text"], page.stem) or any(v.mentions(b["text"], c) for c in contacts)]
            clients.append({"page": path, "stem": page.stem, "title": entry["title"], "contacts": contacts,
                            "log_entries": len(events), "state_changes": len(changed_keys),
                            "total": len(events) + len(changed_keys), "daily_mentions": len(mentions)})
    pages.sort(key=lambda p: (p["page"] != "Memory/MEMORY.md", -(len(p["events"]) + len(p["state_changes"]) + len(p["fresh_state"]))))
    clients.sort(key=lambda c: -c["total"])
    daily = []
    for k in range(7):
        d = v.week_start + timedelta(days=k)
        p = DAILY / f"{d.isoformat()}.md"
        if not p.exists():
            daily.append({"date": d.isoformat(), "path": None})
            continue
        t = read(p)
        pri = re.findall(r"^Priority:\s*(\w+)", t, re.M)
        daily.append({"date": d.isoformat(), "path": rel(p), "entries": len(re.findall(r"^### ", t, re.M)),
                      "bullets": len(re.findall(r"^- ", t, re.M)), "priority": pri[-1] if pri else None,
                      "sections": sorted(set(re.sub(r"\s*\(\d{1,2}:\d{2}\)\s*$", "", s) for s in re.findall(r"^### (.+)$", t, re.M)))})
    return {"clients": clients, "pages": pages, "daily": daily}


def meta_related(page: Path) -> str:
    text = read(page)
    end = text.find("\n---", 3)
    return text[:end] if text.startswith("---") and end != -1 else ""


def check_wiki(v: Vault) -> dict:
    path = WIKI / "log.md"
    entries, cur = [], None
    for i, line in enumerate(read(path).splitlines(), 1):
        m = WIKI_ENTRY_RE.match(line)
        if m:
            cur = {"date": m.group(1), "op": m.group(2).lower(), "title": m.group(3), "line": i, "details": []}
            entries.append(cur)
        elif cur and line.startswith("- "):
            k, _, val = line[2:].partition(":")
            cur["details"].append({"key": k.strip(), "value": val.strip()})
    problems = []
    for prev, e in zip(entries, entries[1:]):
        if e["date"] < prev["date"]:
            problems.append({"id": f"wiki:order:{e['date']}", "kind": "Log out of date order",
                             "text": f"The {e['date']} entry ({e['title']}) comes after the {prev['date']} entry in the file. The wiki log should read oldest to newest.",
                             "source": ref("Wiki/log.md", e["line"], f"## [{e['date']}] {e['op']} | {e['title']}"), "verdict": None, "note": ""})
    week = [e for e in entries if v.in_week(date.fromisoformat(e["date"]))]
    seen_pairs = set()
    for p in sorted(WIKI.rglob("*.md")):  # open contradictions: pages still carrying contradicted_by (SCHEMA.md)
        if "raw" in p.relative_to(WIKI).parts:
            continue
        fm = frontmatter(read(p))
        other = LINK_RE.findall(fm.get("contradicted_by", ""))
        if not other:
            continue
        pair = tuple(sorted([p.stem, other[0].split("/")[-1]]))
        if pair in seen_pairs:
            continue
        seen_pairs.add(pair)
        problems.append({"id": f"wiki:contradiction:{pair[0]}:{pair[1]}", "kind": "Open contradiction",
                         "text": f"[[{pair[0]}]] vs [[{pair[1]}]]: {fm.get('contradiction_note', '').strip(chr(34))}",
                         "source": ref(rel(p), 1, f"contradicted_by: [[{other[0]}]]"), "verdict": None, "note": ""})
    timeline = sorted(({"date": e["date"], "op": e["op"], "title": e["title"], "line": e["line"]} for e in entries), key=lambda e: e["date"])
    return {"week_entries": sorted(week, key=lambda e: e["date"]), "timeline": timeline, "problems": problems}


# ---------- collect / render ----------

def paths_for(week_start: date) -> tuple[Path, Path]:
    stem = f"{week_start.isoformat()}_weekly-review"
    return REVIEWS / f"{stem}.json", REVIEWS / f"{stem}.html"


def carry_judgments(new: dict, old: dict) -> None:
    def walk(o, acc):
        if isinstance(o, dict):
            if "id" in o and "verdict" in o:
                acc[o["id"]] = o
            for val in o.values():
                walk(val, acc)
        elif isinstance(o, list):
            for val in o:
                walk(val, acc)
    prev: dict = dict(old.get("judgments", {}))  # verdicts for flags that come and go stay on file
    found: dict = {}
    walk(old, found)
    prev.update({k: {"verdict": o.get("verdict"), "note": o.get("note", "")} for k, o in found.items() if o.get("verdict") or o.get("note")})
    cur: dict = {}
    walk(new, cur)
    for k, o in cur.items():
        if k in prev:
            o["verdict"], o["note"] = prev[k].get("verdict"), prev[k].get("note", "")
    new["judgments"] = prev


def collect(today: date, week_of: date) -> Path:
    ws, we = week_bounds(week_of)
    v = Vault(today, ws, we)
    items = active_items(v)
    overdue, waiting = check_overdue(v, items)
    data = {
        "week": {"start": ws.isoformat(), "end": we.isoformat(), "today": today.isoformat(),
                 "collected": now().strftime("%Y-%m-%d %H:%M")},
        "vault": VAULT,
        "notes_index": v.notes,
        "contradictions": check_contradictions(v),
        "overdue": overdue,
        "waiting": waiting,
        "days": check_days(v, items),
        "changes": check_changes(v),
        "wiki": check_wiki(v),
    }
    jpath, _ = paths_for(ws)
    if jpath.exists():
        try:
            carry_judgments(data, json.loads(jpath.read_text(encoding="utf-8")))
        except json.JSONDecodeError:
            pass
    REVIEWS.mkdir(exist_ok=True)
    jpath.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
    print(f"Wrote {rel(jpath)}")
    print(f"  contradiction candidates: {len(data['contradictions'])}")
    print(f"  overdue active items:     {len(overdue)}  (waiting a while: {len(waiting)})")
    print(f"  busy days / clashes:      {len(data['days'])} / {sum(1 for d in data['days'] if d['clashes'])}")
    print(f"  pages changed this week:  {len(data['changes']['pages'])}; clients: " + ", ".join(f"{c['title']} {c['total']}" for c in data["changes"]["clients"]))
    print(f"  wiki entries this week:   {len(data['wiki']['week_entries'])}; wiki problems: {len(data['wiki']['problems'])}")
    print("Next: judge every contradiction, overdue item and wiki problem (verdict + note), then run render.")
    return jpath


# ---------- HTML ----------

CSS = """
:root{--bg:#f6f5f1;--card:#fff;--ink:#1d1d1b;--muted:#6b6a65;--line:#e4e2dc;--accent:#2f5d50;
--red:#b3261e;--red-bg:#fbeceb;--amber:#9a6200;--amber-bg:#fdf3e1;--green:#2e7d4f;--green-bg:#e8f4ec;--blue:#2b5c9e;--blue-bg:#e9f0fa;--chip:#efede7}
@media (prefers-color-scheme:dark){:root{--bg:#141413;--card:#1f1f1d;--ink:#ecebe6;--muted:#a09e97;--line:#33322f;--accent:#7fbfa9;
--red:#f2b8b5;--red-bg:#3a1f1d;--amber:#f0c674;--amber-bg:#352a14;--green:#8fd1a8;--green-bg:#1b2e22;--blue:#9cc0f0;--blue-bg:#1b2636;--chip:#2a2a27}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,sans-serif}
main{max-width:980px;margin:0 auto;padding:40px 24px 80px}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
header h1{font-size:30px;margin:0 0 4px;letter-spacing:-.01em}
header .sub{color:var(--muted)}
.strip{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:26px 0 34px}
.stat{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;color:var(--ink)}
.stat:hover{text-decoration:none;border-color:var(--accent)}
.stat .n{font-size:28px;font-weight:700;line-height:1.1}
.stat .l{font-size:13px;color:var(--muted)}
.stat.bad{border-left:4px solid var(--red)}.stat.bad .n{color:var(--red)}
.stat.warn{border-left:4px solid var(--amber)}.stat.warn .n{color:var(--amber)}
.stat.ok{border-left:4px solid var(--green)}.stat.ok .n{color:var(--green)}
.stat.info{border-left:4px solid var(--blue)}
section{margin:0 0 44px}
section>h2{font-size:20px;margin:0 0 2px;display:flex;align-items:center;gap:10px}
section>.why{color:var(--muted);margin:0 0 16px;font-size:14px}
.tag{font-size:12px;font-weight:600;padding:2px 9px;border-radius:99px;background:var(--chip);color:var(--muted);white-space:nowrap}
.tag.bad{background:var(--red-bg);color:var(--red)}.tag.warn{background:var(--amber-bg);color:var(--amber)}
.tag.ok{background:var(--green-bg);color:var(--green)}.tag.info{background:var(--blue-bg);color:var(--blue)}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin:0 0 12px}
.card.bad{border-left:4px solid var(--red)}.card.warn{border-left:4px solid var(--amber)}.card.muted{opacity:.75}
.card h3{font-size:16px;margin:0 0 6px;display:flex;gap:8px;align-items:baseline;flex-wrap:wrap}
.quote{border-left:3px solid var(--line);padding:2px 0 2px 12px;margin:8px 0;color:var(--ink)}
.note{background:var(--chip);border-radius:8px;padding:8px 12px;margin:10px 0 4px;font-size:14px}
.src{font:12.5px/1.4 ui-monospace,SFMono-Regular,Consolas,monospace;color:var(--muted)}
.src a{color:var(--muted)}.src a:hover{color:var(--accent)}
ul.ev{list-style:none;padding:0;margin:6px 0 0}
ul.ev li{padding:7px 0;border-top:1px dashed var(--line);font-size:14px}
ul.ev .d{font-weight:600;margin-right:6px}
.why-ev{color:var(--muted);font-size:12.5px}
.empty{color:var(--muted);background:var(--card);border:1px dashed var(--line);border-radius:12px;padding:14px 18px}
details{margin-top:8px}summary{cursor:pointer;color:var(--muted);font-size:14px}
.agenda{position:relative;height:auto;margin:10px 0 6px}
.track{position:relative;height:34px;background:repeating-linear-gradient(90deg,var(--chip) 0,var(--chip) 1px,transparent 1px,transparent calc(100%/13));border-radius:8px;margin-bottom:4px}
.blk{position:absolute;top:4px;height:26px;border-radius:6px;background:var(--blue-bg);color:var(--blue);font-size:12px;font-weight:600;padding:4px 6px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;border:1px solid transparent}
.blk.clash{background:var(--red-bg);color:var(--red);border-color:var(--red)}
.hours{position:relative;height:16px;font-size:11px;color:var(--muted);margin-bottom:8px}
.hours span{position:absolute;transform:translateX(-50%);white-space:nowrap}.hours span:first-child{transform:none}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}
th,td{text-align:left;padding:10px 14px;border-bottom:1px solid var(--line);font-size:14px}
th{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted);font-weight:600}
td.num{text-align:right;font-variant-numeric:tabular-nums}
tr.quiet td{color:var(--muted)}
.days{display:grid;grid-template-columns:repeat(7,1fr);gap:8px;margin:14px 0 18px}
.dcell{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px;font-size:13px;min-height:78px}
.dcell b{display:block}.dcell.none{opacity:.55}
.pg{margin:0 0 12px}.pg h3 a{color:var(--ink)}
.was{color:var(--muted);text-decoration:line-through;text-decoration-color:var(--line)}
.arrow{color:var(--accent);font-weight:700;margin:0 6px}
.tl{position:relative;height:56px;margin:18px 0 6px;border-bottom:2px solid var(--line)}
.dot{position:absolute;bottom:-7px;width:12px;height:12px;border-radius:50%;transform:translateX(-50%);background:var(--accent);border:2px solid var(--card)}
.dot.query{background:var(--blue)}.dot.lint{background:var(--amber)}.dot.wk{box-shadow:0 0 0 3px var(--green-bg)}
.wkband{position:absolute;top:0;bottom:0;background:var(--green-bg);border-radius:6px 6px 0 0}
.tlx{display:flex;justify-content:space-between;font-size:11px;color:var(--muted)}
.legend{font-size:12px;color:var(--muted);display:flex;gap:14px;margin-top:6px}
.legend i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px;vertical-align:-1px}
footer{color:var(--muted);font-size:13px;margin-top:50px;border-top:1px solid var(--line);padding-top:14px}
"""


class Renderer:
    def __init__(self, data: dict):
        self.d = data
        self.notes = data.get("notes_index", {})
        self.vault = data.get("vault", VAULT)
        self.today = date.fromisoformat(data["week"]["today"])

    def url(self, path: str) -> str:
        return f"obsidian://open?vault={quote(self.vault)}&file={quote(path, safe='')}"

    def src(self, r: dict | None, label: str | None = None) -> str:
        if not r:
            return ""
        where = f"{r['path']}:{r['line']}" if r.get("line") else r["path"]
        return f'<a class="src" href="{self.url(r["path"])}" title="Open in Obsidian">{html.escape(label or where)}</a>'

    def inline(self, text: str) -> str:
        text = (text or "").replace("—", "-").replace("–", "-")
        out = html.escape(text)
        out = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", out)

        def link(m):
            name = m.group(1).strip()
            path = self.notes.get(name.split("/")[-1])
            return f'<a href="{self.url(path)}">{html.escape(name)}</a>' if path else html.escape(name)
        return re.sub(r"\[\[([^\]|#]+)(?:[#|][^\]]*)?\]\]", link, out)

    @staticmethod
    def day(iso: str | None) -> str:
        return fmt_day(date.fromisoformat(iso)) if iso else ""

    def status(self, f: dict) -> tuple[str, str]:
        v = (f.get("verdict") or "").lower()
        if v == "confirmed":
            return "bad", "Confirmed"
        if v == "dismissed":
            return "", "Dismissed"
        return "warn", "Unverified"

    def note(self, f: dict) -> str:
        return f'<div class="note">{self.inline(f["note"])}</div>' if f.get("note") else ""

    def evidence(self, ev: list[dict], empty: str) -> str:
        if not ev:
            return f'<p class="why-ev">{html.escape(empty)}</p>'
        lis = "".join(
            f'<li><span class="d">{self.day(e.get("date"))}</span>{self.inline(e["text"])}'
            f'<div>{self.src(e)}{(" &middot; <span class=why-ev>" + html.escape(e["why"]) + "</span>") if e.get("why") else ""}</div></li>'
            for e in ev
        )
        return f'<ul class="ev">{lis}</ul>'

    def split(self, flags: list[dict]) -> tuple[list[dict], list[dict]]:
        order = {"confirmed": 0, None: 1, "": 1}
        live = sorted([f for f in flags if (f.get("verdict") or "") != "dismissed"], key=lambda f: order.get(f.get("verdict"), 1))
        return live, [f for f in flags if f.get("verdict") == "dismissed"]

    def dismissed(self, flags: list[dict], render) -> str:
        if not flags:
            return ""
        return f'<details><summary>{len(flags)} dismissed after checking</summary>{"".join(render(f, True) for f in flags)}</details>'

    # sections
    def contradiction_card(self, f: dict, muted: bool = False) -> str:
        cls, label = self.status(f)
        return (
            f'<div class="card {"muted" if muted else cls}"><h3>{self.inline(f["key"])} <span class="tag {cls}">{label}</span>'
            f'<span class="tag">{html.escape(f["owner"])}</span></h3>'
            f'<div class="why-ev">The line says, as of {self.day(f["dated"])}:</div>'
            f'<div class="quote">{self.inline(f["source"]["text"])}</div>{self.src(f["source"])}'
            f'{self.note(f)}<div class="why-ev" style="margin-top:10px">Newer evidence</div>{self.evidence(f["evidence"], "")}</div>'
        )

    def overdue_card(self, f: dict, muted: bool = False) -> str:
        cls, label = self.status(f)
        late = f'{f["days_late"]} day{"s" if f["days_late"] != 1 else ""} late'
        return (
            f'<div class="card {"muted" if muted else cls}"><h3>{self.inline(f["summary"])} <span class="tag {cls}">{label}</span>'
            f'<span class="tag bad">due {self.day(f["due"])}, {late}</span></h3>'
            f'<div class="quote">{self.inline(f["source"]["text"])}</div>{self.src(f["source"])}{self.note(f)}'
            f'<div class="why-ev" style="margin-top:10px">Logs that might show it done</div>'
            f'{self.evidence(f["evidence"], "No log since it was added shows it done.")}</div>'
        )

    def day_card(self, dd: dict, stale_ids: set[str]) -> str:
        clash_idx = {i for pair in dd["clashes"] for i in pair}
        lo, hi = 7 * 60, 20 * 60
        blocks = ""
        timed = [(i, c) for i, c in enumerate(dd["items"]) if c["start"] is not None]
        rows: list[list[tuple[int, int]]] = []
        placed = []
        for i, c in timed:
            s, e = max(c["start"], lo), min(c["end"], hi)
            row = next((k for k, r in enumerate(rows) if all(e <= a or s >= b for a, b in r)), None)
            if row is None:
                rows.append([])
                row = len(rows) - 1
            rows[row].append((s, e))
            placed.append((row, i, c, s, e))
        tracks = ""
        for k in range(len(rows)):
            blocks = "".join(
                f'<div class="blk {"clash" if i in clash_idx else ""}" style="left:{(s - lo) / (hi - lo) * 100:.2f}%;width:{max((e - s) / (hi - lo) * 100, 4):.2f}%" '
                f'title="{html.escape(c["label"])}">{html.escape(c["label"].split(": ", 1)[-1])}</div>'
                for row, i, c, s, e in placed if row == k
            )
            tracks += f'<div class="track">{blocks}</div>'
        hours = "".join(f'<span style="left:{(h * 60 - lo) / (hi - lo) * 100:.2f}%">{fmt_time(h * 60)}</span>' for h in range(7, 21, 2))
        agenda = f'<div class="agenda">{tracks}<div class="hours">{hours}</div></div>' if tracks else ""
        lis = ""
        for i, c in enumerate(dd["items"]):
            when = f'{fmt_time(c["start"])} - {fmt_time(c["end"])}' if c["start"] is not None else ("deadline" if c["kind"] == "deadline" else "no time set")
            tags = ""
            if i in clash_idx:
                tags += ' <span class="tag bad">overlaps</span>'
            if c["kind"] == "deadline":
                tags += ' <span class="tag">deadline</span>'
            if stale_ids & set(c["source_ids"]):
                tags += ' <span class="tag warn">from a stale line</span>'
            srcs = " &middot; ".join(self.src(s) for s in c["sources"])
            lis += (f'<li><span class="d">{html.escape(when)}</span><b>{self.inline(c["label"])}</b>{tags}'
                    f'<div>{self.inline(c["snippet"])}</div><div>{srcs}</div></li>')
        cls = "bad" if dd["clashes"] else "warn"
        badge = f'<span class="tag bad">{len(dd["clashes"])} clash{"es" if len(dd["clashes"]) != 1 else ""}</span>' if dd["clashes"] else ""
        return (f'<div class="card {cls}"><h3>{self.day(dd["date"])} <span class="tag">{len(dd["items"])} commitments</span>{badge}</h3>'
                f'{agenda}{self.note(dd)}<ul class="ev">{lis}</ul></div>')

    def changes(self) -> str:
        ch = self.d["changes"]
        rows = ""
        for c in ch["clients"]:
            contacts = ", ".join(self.inline(f"[[{x}]]") for x in c["contacts"]) or "-"
            rows += (f'<tr class="{"quiet" if c["total"] == 0 else ""}"><td><a href="{self.url(c["page"])}"><b>{html.escape(c["title"])}</b></a></td>'
                     f'<td class="num">{c["log_entries"]}</td><td class="num">{c["state_changes"]}</td><td class="num"><b>{c["total"]}</b></td>'
                     f'<td class="num">{c["daily_mentions"]}</td><td>{contacts}</td></tr>')
        table = ('<table><tr><th>Client page</th><th style="text-align:right">Log entries</th><th style="text-align:right">State lines changed</th>'
                 f'<th style="text-align:right">Page changes</th><th style="text-align:right">Daily-log mentions</th><th>Contacts</th></tr>{rows}</table>'
                 if rows else '<div class="empty">No client pages (category: client) yet.</div>')
        cells = ""
        for dl in ch["daily"]:
            d = date.fromisoformat(dl["date"])
            if not dl["path"]:
                cells += f'<div class="dcell none"><b>{fmt_day(d)}</b>no log</div>'
                continue
            pri = f'<span class="tag {"bad" if (dl["priority"] or "").upper() == "HIGH" else ""}">{html.escape(dl["priority"])}</span>' if dl["priority"] else ""
            cells += (f'<div class="dcell"><b><a href="{self.url(dl["path"])}">{fmt_day(d)}</a></b>{dl["entries"]} entries, {dl["bullets"]} notes'
                      f'<div style="margin-top:4px">{pri}</div></div>')
        pages = ""
        for p in ch["pages"]:
            items = ""
            tidy = lambda t: re.sub(r"\s*->\s*\[\[[^\]]+\]\]\s*$", "", re.sub(r"^\(\d{4}-\d{2}-\d{2}\):?\s*", "", t or ""))
            for s in p["state_changes"]:
                now_html = self.inline(tidy(s["now"])) if s["now"] else "<i>line no longer in Current State</i>"
                items += (f'<li><span class="d">{self.day(s["when"])}</span><b>{self.inline(s["key"])}</b><div>'
                          f'<span class="was">{self.inline(tidy(s["was"]))}</span><span class="arrow">&rarr;</span>{now_html}</div>'
                          f'<div>{self.src(s["source"], "old line in Log")} &middot; {self.src(s["now_source"], "current line") if s["now_source"] else ""}</div></li>')
            for s in p["fresh_state"]:
                items += f'<li><span class="d">{self.day(s.get("date"))}</span><span class="tag info">now</span> {self.inline(s["text"])}<div>{self.src(s)}</div></li>'
            for e in p["events"]:
                items += f'<li><span class="d">{self.day(e.get("date"))}</span>{self.inline(re.sub(r"^[(]\d{4}-\d{2}-\d{2}[)]\s*", "", e["text"]))}<div>{self.src(e)}</div></li>'
            n = len(p["state_changes"]) + len(p["fresh_state"]) + len(p["events"])
            pages += (f'<div class="card pg"><h3><a href="{self.url(p["page"])}">{html.escape(p["title"])}</a>'
                      f'<span class="tag">{html.escape(p["category"])}</span><span class="tag info">{n} change{"s" if n != 1 else ""}</span></h3>'
                      f'<ul class="ev">{items}</ul></div>')
        return (f'<h3 style="font-size:15px;margin:0 0 8px">Changes per client page</h3>{table}'
                f'<h3 style="font-size:15px;margin:22px 0 0">Daily logs</h3><div class="days">{cells}</div>'
                f'<h3 style="font-size:15px;margin:0 0 8px">Page by page</h3>{pages or "<div class=empty>No page changed this week.</div>"}')

    def wiki(self) -> str:
        w = self.d["wiki"]
        ws, we = date.fromisoformat(self.d["week"]["start"]), date.fromisoformat(self.d["week"]["end"])
        live, gone = self.split(w["problems"])

        def prob(f, muted=False):
            cls, label = self.status(f)
            return (f'<div class="card {"muted" if muted else cls}"><h3>{html.escape(f["kind"])} <span class="tag {cls}">{label}</span></h3>'
                    f'<div>{self.inline(f["text"])}</div>{self.src(f["source"])}{self.note(f)}</div>')
        out = "".join(prob(f) for f in live) + self.dismissed(gone, prob)
        tl = w["timeline"]
        if tl:
            first = min(date.fromisoformat(t["date"]) for t in tl + [{"date": ws.isoformat()}])
            last = max(date.fromisoformat(t["date"]) for t in tl + [{"date": we.isoformat()}])
            span = max((last - first).days, 1)
            pos = lambda d: (date.fromisoformat(d) - first).days / span * 100 if isinstance(d, str) else (d - first).days / span * 100
            band = f'<div class="wkband" style="left:{pos(ws):.2f}%;width:{max(pos(we) - pos(ws), 1):.2f}%" title="This week"></div>'
            dots = "".join(
                f'<a class="dot {t["op"]} {"wk" if ws.isoformat() <= t["date"] <= we.isoformat() else ""}" style="left:{pos(t["date"]):.2f}%" '
                f'href="{self.url("Wiki/log.md")}" title="{html.escape(self.day(t["date"]) + ": " + t["op"] + " | " + t["title"])}"></a>'
                for t in tl
            )
            out += (f'<div class="card"><h3>When you added to the wiki <span class="tag">{len(tl)} log entries</span></h3>'
                    f'<div class="tl">{band}{dots}</div><div class="tlx"><span>{fmt_day(first)}</span><span>{fmt_day(last)}</span></div>'
                    '<div class="legend"><span><i style="background:var(--accent)"></i>ingest</span><span><i style="background:var(--blue)"></i>query</span>'
                    '<span><i style="background:var(--amber)"></i>lint</span><span><i style="background:var(--green-bg);border:1px solid var(--green)"></i>this week</span></div></div>')
        if w["week_entries"]:
            for e in w["week_entries"]:
                det = "".join(f'<li><span class="d">{html.escape(d["key"])}</span>{self.inline(d["value"])}</li>' for d in e["details"])
                out += (f'<div class="card"><h3>{self.day(e["date"])} <span class="tag info">{html.escape(e["op"])}</span> {html.escape(e["title"])}</h3>'
                        f'<ul class="ev">{det}</ul>{self.src({"path": "Wiki/log.md", "line": e["line"]})}</div>')
        else:
            out += '<div class="empty">Nothing added to the wiki this week.</div>'
        return out

    def page(self) -> str:
        d = self.d
        ws, we = date.fromisoformat(d["week"]["start"]), date.fromisoformat(d["week"]["end"])
        con_live, con_gone = self.split(d["contradictions"])
        od_live, od_gone = self.split(d["overdue"])
        stale_ids = {f'{c["source"]["path"]}:{c["source"]["line"]}' for c in d["contradictions"] if c.get("verdict") == "confirmed"}
        days = sorted(d["days"], key=lambda x: (not x["clashes"], x["date"]))
        clashes = sum(len(x["clashes"]) for x in days)
        wiki_live = [p for p in d["wiki"]["problems"] if p.get("verdict") != "dismissed"]
        client_total = sum(c["total"] for c in d["changes"]["clients"])
        page_changes = sum(len(p["events"]) + len(p["state_changes"]) + len(p["fresh_state"]) for p in d["changes"]["pages"])
        unjudged = sum(1 for f in d["contradictions"] + d["overdue"] + d["wiki"]["problems"] if not f.get("verdict"))

        def stat(n, label, anchor, bad="bad"):
            return f'<a class="stat {bad if n else "ok"}" href="#{anchor}"><div class="n">{n}</div><div class="l">{label}</div></a>'
        strip = (stat(len(con_live), "Current State lines contradicted", "contradictions")
                 + stat(len(od_live), "Active items overdue", "overdue")
                 + stat(clashes, "Time clashes", "days")
                 + stat(len(days), "Days with 2+ commitments", "days", "warn")
                 + stat(len(wiki_live), "Wiki problems", "wiki", "warn")
                 + f'<a class="stat info" href="#changes"><div class="n">{client_total}</div><div class="l">Client page changes ({page_changes} across all pages)</div></a>')

        con = "".join(self.contradiction_card(f) for f in con_live) + self.dismissed(con_gone, self.contradiction_card)
        od = "".join(self.overdue_card(f) for f in od_live) + self.dismissed(od_gone, self.overdue_card)
        if d["waiting"]:
            od += '<div class="card"><h3>Waiting a while <span class="tag">no due date</span></h3><ul class="ev">' + "".join(
                f'<li><span class="d">{w["days"]} days</span>{self.inline(w["summary"])}<div>{self.src(w["source"])}</div></li>' for w in d["waiting"]) + "</ul></div>"
        dy = "".join(self.day_card(x, stale_ids) for x in days)

        def sec(anchor, title, why, body, n, kind):
            tag = f'<span class="tag {kind if n else "ok"}">{n if n else "clear"}</span>'
            return f'<section id="{anchor}"><h2>{title} {tag}</h2><p class="why">{why}</p>{body or "<div class=empty>Nothing to flag.</div>"}</section>'

        body = (
            sec("contradictions", "Current State contradicted by newer logs",
                "Lines in a Current State block that a later daily log or page Log disagrees with. The newer evidence wins; reflect fixes the line.", con, len(con_live), "bad")
            + sec("overdue", "Active items past their due date",
                  "Due before today, and no log since shows them done. Due today is on schedule.", od, len(od_live), "bad")
            + sec("days", "Two or more commitments on one day",
                  f"From every Current State line and Active Item, {fmt_day(self.today)} through {fmt_day(self.today + timedelta(days=LOOKAHEAD_DAYS))}. Overlapping times are clashes.",
                  dy, len(days), "bad" if clashes else "warn")
            + sec("changes", "What changed this week",
                  "Log entries and Current State lines dated this week, page by page. Struck-through text is the line it replaced.", self.changes(), page_changes, "info")
            + sec("wiki", "Wiki activity", "What was added to the wiki and when, from Wiki/log.md.", self.wiki(), len(wiki_live), "warn")
        )
        pending = f" &middot; {unjudged} flag{'s' if unjudged != 1 else ''} not yet checked by the assistant" if unjudged else ""
        return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Weekly review: {fmt_day(ws)} - {fmt_day(we)}, {we.year}</title><style>{CSS}</style></head>
<body><main>
<header><h1>Weekly review</h1><div class="sub">{fmt_day(ws)} - {fmt_day(we)}, {we.year} &middot; as of {fmt_day(self.today)}{pending}</div></header>
<div class="strip">{strip}</div>
{body}
<footer>Built by the weekly-review skill from {html.escape(", ".join(["the daily logs", "Memory/MEMORY.md", "Wiki/entities", "Wiki/concepts", "Wiki/log.md"]))}. Every link opens the note in Obsidian. The review reports; reflect fixes.</footer>
</main></body></html>
"""


def judge(week_of: date, fid: str, verdict: str, note: str) -> None:
    ws, _ = week_bounds(week_of)
    jpath, _ = paths_for(ws)
    data = json.loads(jpath.read_text(encoding="utf-8"))
    hits = []

    def walk(o):
        if isinstance(o, dict):
            if o.get("id") == fid and "verdict" in o:
                hits.append(o)
            for val in o.values():
                walk(val)
        elif isinstance(o, list):
            for val in o:
                walk(val)
    walk(data)
    if not hits:
        raise SystemExit(f"No flag with id {fid!r} in {rel(jpath)}")
    for o in hits:
        o["verdict"] = None if verdict == "clear" else verdict
        o["note"] = note.replace("—", "-").replace("–", "-")
    data.setdefault("judgments", {})[fid] = {"verdict": hits[0]["verdict"], "note": hits[0]["note"]}
    jpath.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
    print(f"{fid}: {verdict}")


def render(week_of: date) -> Path:
    ws, _ = week_bounds(week_of)
    jpath, hpath = paths_for(ws)
    if not jpath.exists():
        raise SystemExit(f"No {rel(jpath)} yet. Run collect first.")
    data = json.loads(jpath.read_text(encoding="utf-8"))
    hpath.write_text(Renderer(data).page(), encoding="utf-8", newline="\n")
    print(f"Wrote {rel(hpath)}")
    return hpath


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["collect", "judge", "render"])
    ap.add_argument("args", nargs="*", help="judge: <id> <confirmed|dismissed|clear> [note]")
    ap.add_argument("--week", help="any date in the week to review (default: today)")
    ap.add_argument("--today", help="pretend today is this date (default: now, or DEMO_NOW)")
    a = ap.parse_args()
    today = date.fromisoformat(a.today) if a.today else now().date()
    week_of = date.fromisoformat(a.week) if a.week else today
    if a.cmd == "collect":
        collect(today, week_of)
    elif a.cmd == "judge":
        if len(a.args) < 2 or a.args[1] not in ("confirmed", "dismissed", "clear"):
            raise SystemExit("usage: judge <id> <confirmed|dismissed|clear> [note]")
        judge(week_of, a.args[0], a.args[1], " ".join(a.args[2:]))
    else:
        render(week_of)
