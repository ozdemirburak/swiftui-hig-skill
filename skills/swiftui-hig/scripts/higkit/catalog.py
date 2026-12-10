"""Headings with line ranges, and the catalog of Apple's rules with stable IDs.

HIG rule IDs:  hig:<page-slug>#<heading-anchor>/<first-six-words-of-the-rule>
App Review:    asrg:<guideline number>, e.g. asrg:4.2.1
Each rule also carries a digest of its whole text (the bold sentence and the paragraph or
section that follows), so a change anywhere in the rule, not only its first sentence, is noticed.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import NamedTuple

from .fsutil import read_text
from .render import heading_anchor

_FENCE = re.compile(r"^(```|~~~)")
_HEADING = re.compile(r"^(#{1,6}) +(.+?)\s*$")
_BOLD_LEAD = re.compile(r"^(?:(?:[-*]|\d+\.) +)?\*\*(?P<bold>(?:[^*]|\*(?!\*))+?)\*\*(?P<after>[.?!])?")
_ASRG_HEADING = re.compile(r"^#{2,6} (?P<num>\d+(?:\.\d+)*)\.?(?: (?P<title>.*))?$")


class Heading(NamedTuple):
    file: str
    start: int   # 1-based line of the heading
    end: int     # last line of its section (before the next heading of the same or higher level)
    level: int
    anchor: str  # GitHub-style anchor; repeated headings get -1, -2 (position-dependent)
    path: str    # "Tab bars › Platform considerations › iOS" (page title first)
    rule_anchor: str = ""  # anchor used in rule IDs: stable even for repeated headings


class Rule(NamedTuple):
    id: str
    file: str
    line: int
    heading: str
    text: str
    digest: str = ""


_LINK_TARGET = re.compile(r"\]\([^)]*\)")


def _digest(lines: list) -> str:
    """Fingerprint of a rule's words. Link targets are left out, so Apple moving a link isn't a rule change."""
    text = _LINK_TARGET.sub("]", " ".join(l.strip() for l in lines if l.strip()))
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:12]


def headings(file: str, markdown: str) -> list:
    lines = markdown.split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    found = []  # (line, level, text, anchor)
    seen: dict = {}
    fenced = False
    for number, line in enumerate(lines, start=1):
        if _FENCE.match(line):
            fenced = not fenced
            continue
        match = None if fenced else _HEADING.match(line)
        if match:
            text = match.group(2)
            found.append((number, len(match.group(1)), text, heading_anchor(text, seen)))
    out = []
    stack: list = []
    for i, (start, level, text, anchor) in enumerate(found):
        end = len(lines)
        for later_start, later_level, _, _ in found[i + 1:]:
            if later_level <= level:
                end = later_start - 1
                break
        stack = [s for s in stack if s[0] < level] + [(level, text)]
        path = " › ".join(t for _, t in stack)
        # A repeated heading ("Web" twice) gets a position number from GitHub's rule, which shifts
        # if Apple adds another one earlier. For rule IDs use the heading's whole path instead.
        rule_anchor = anchor
        if anchor != heading_anchor(text):
            rule_anchor = heading_anchor(" ".join(t for lvl, t in stack if lvl >= 2))
        out.append(Heading(file, start, end, level, anchor, path, rule_anchor))
    return out


def rule_key(text: str) -> str:
    words = re.findall(r"[a-z0-9]+", text.lower().replace("’", "").replace("'", ""))
    return "-".join(words[:6]) or "rule"


def _unique(rule_id: str, taken: set) -> str:
    candidate, n = rule_id, 2
    while candidate in taken:
        candidate, n = f"{rule_id}-{n}", n + 1
    taken.add(candidate)
    return candidate


def hig_rules(slug: str, file: str, markdown: str, taken: set) -> list:
    """Every bold lead sentence (Apple's guideline style) that ends like a sentence and has 2+ words."""
    lines = markdown.split("\n")
    heading_at = {h.start: h for h in headings(file, markdown)}
    candidates = []  # (line number, rule anchor, path, bold)
    anchor, path = "top", ""
    fenced = False
    for number, line in enumerate(lines, start=1):
        if _FENCE.match(line):
            fenced = not fenced
            continue
        if fenced:
            continue
        if number in heading_at:
            h = heading_at[number]
            if h.level >= 2:
                anchor, path = h.rule_anchor, h.path
            continue
        match = _BOLD_LEAD.match(line)
        if not match:
            continue
        bold = match.group("bold").strip()
        # Apple sometimes puts the closing period outside the bold: **Avoid ten dots**.
        if not re.search(r"[.?!]$", bold) and match.group("after"):
            bold += match.group("after")
        # A rule is a sentence ("Launch instantly." counts); a bare label ("Content layer") is not.
        if not re.search(r"[.?!]$", bold) or len(bold.split()) < 2:
            continue
        candidates.append((number, anchor, path, bold))
    stops = sorted(set(heading_at) | {c[0] for c in candidates} | {len(lines) + 1})
    rules = []
    for number, anchor, path, bold in candidates:
        end = next(s for s in stops if s > number)
        rule_id = _unique(f"hig:{slug}#{anchor}/{rule_key(bold)}", taken)
        rules.append(Rule(rule_id, file, number, path, bold, _digest(lines[number - 1:end - 1])))
    return rules


def asrg_rules(file: str, markdown: str, taken: set) -> list:
    rules = []
    lines = markdown.split("\n")
    for index, line in enumerate(lines):
        match = _ASRG_HEADING.match(line)
        if not match:
            continue
        title = (match.group("title") or "").strip()
        body = []
        for following in lines[index + 1:]:
            if following.startswith("#"):
                break  # a parent guideline's own text ends at its first child
            body.append(following)
        first = next((l.strip() for l in body if l.strip()), "")
        sentence = re.split(r"(?<=[.!?])\s", first, maxsplit=1)[0] if first else ""
        text = (title + (": " if title and sentence else "") + sentence)[:240] or match.group("num")
        rule_id = _unique(f"asrg:{match.group('num')}", taken)
        rules.append(Rule(rule_id, file, index + 1, f"{match.group('num')} {title}".strip(), text, _digest([line] + body)))
    return rules


def _cell(text: str) -> str:
    return re.sub(r"[\t\r\n]+", " ", str(text))


def render_headings(items: list) -> str:
    rows = ["file\tstart\tend\tlevel\tanchor\tpath"]
    rows += ["\t".join(_cell(v) for v in (h.file, h.start, h.end, h.level, h.anchor, h.path)) for h in items]
    return "\n".join(rows) + "\n"


def render_rules(rules: list) -> str:
    rows = ["id\tfile\tline\theading\ttext\tdigest"]
    rows += ["\t".join(_cell(v) for v in (r.id, r.file, r.line, r.heading, r.text, r.digest)) for r in rules]
    return "\n".join(rows) + "\n"


def write_headings(items: list, path: Path) -> None:
    path.write_text(render_headings(items), encoding="utf-8")


def write_rules(rules: list, path: Path) -> None:
    path.write_text(render_rules(rules), encoding="utf-8")


def read_rules(path: Path) -> list:
    out = []
    for row in read_text(path).split("\n")[1:]:
        if not row.strip():
            continue
        parts = row.split("\t")
        if len(parts) >= 5:
            try:
                out.append(Rule(parts[0], parts[1], int(parts[2]), parts[3], parts[4], parts[5] if len(parts) > 5 else ""))
            except ValueError:
                continue
    return out


def read_headings(path: Path) -> list:
    out = []
    for row in read_text(path).split("\n")[1:]:
        parts = row.split("\t")
        if len(parts) >= 6:
            try:
                out.append(Heading(parts[0], int(parts[1]), int(parts[2]), int(parts[3]), parts[4], parts[5]))
            except ValueError:
                continue
    return out
