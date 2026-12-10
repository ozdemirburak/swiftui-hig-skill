"""What changed between two refreshes, and which hand-written files that affects."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import NamedTuple

from . import catalog
from .fsutil import read_text, write_atomic

# hig:<page>#<anchor>/<rule>, a whole section hig:<page>#<anchor>, or asrg:<number>
RULE_ID = re.compile(r"(?:hig:[a-z0-9-]+#[a-z0-9_-]*(?:/[a-z0-9-]+)?|asrg:\d+(?:\.\d+)*)")
CHECK_HEADING = re.compile(r"^### +([A-Z][A-Z0-9]*-\d+)\b")
PENDING_LIST_CAP = 50


class RuleDiff(NamedTuple):
    added: list
    changed: list
    removed: list


def is_section_ref(ref: str) -> bool:
    return ref.startswith("hig:") and "/" not in ref


def rule_versions(path: Path) -> dict:
    """{rule id: (text, digest)}: a rule changes when either its sentence or its whole text changes."""
    return {r.id: (r.text, r.digest) for r in catalog.read_rules(path)}


def rule_texts(path: Path) -> dict:
    """{rule id: text}."""
    return {r.id: r.text for r in catalog.read_rules(path)}


def diff_rules(old: dict, new: dict) -> RuleDiff:
    return RuleDiff(sorted(set(new) - set(old)),
                    sorted(k for k in set(old) & set(new) if old[k] != new[k]),
                    sorted(set(old) - set(new)))


def section_digests(apple: Path, refs: set) -> dict:
    """{hig:<page>#<anchor>: digest of that section's lines} for the section references asked for."""
    wanted = {r for r in refs if is_section_ref(r)}
    out: dict = {}
    if not wanted:
        return out
    lines_cache: dict = {}
    for h in catalog.read_headings(apple / "headings.tsv"):
        if not h.file.startswith("hig/"):
            continue
        ref = f"hig:{h.file[4:-3]}#{h.anchor}"
        if ref in wanted:
            lines = lines_cache.setdefault(h.file, read_text(apple / h.file).split("\n"))
            text = re.sub(r"\]\([^)]*\)", "]", " ".join(l.strip() for l in lines[h.start - 1:h.end] if l.strip()))
            out[ref] = hashlib.sha1(text.encode("utf-8")).hexdigest()[:12]
    return out


def check_citations(skill: Path) -> dict:
    """{check_id: [rule or section ids it cites]} from checks/*.md, where each check starts with '### ID ...'."""
    out: dict = {}
    for path in sorted((skill / "checks").glob("*.md")):
        current = None
        for line in read_text(path).split("\n"):
            match = CHECK_HEADING.match(line)
            if match:
                current = match.group(1)
                out.setdefault(current, [])
            elif line.startswith("## ") or line.startswith("# "):
                current = None
            elif current:
                out[current].extend(RULE_ID.findall(line))
    return out


def other_citations(skill: Path, data: Path | None = None) -> dict:
    """{file: [ids]} for files other than checks/ that cite rules: coverage, SKILL.md, workflows, lessons."""
    data = data or skill
    out: dict = {}
    files = [skill / "coverage.tsv", skill / "SKILL.md", *sorted((skill / "workflows").glob("*.md"))]
    for path in files:
        ids = RULE_ID.findall(read_text(path))
        if ids:
            out[path.relative_to(skill).as_posix()] = ids
    ids = RULE_ID.findall(read_text(data / "lessons.md"))
    if ids:
        out["lessons.md"] = ids
    return out


def classified_rules(skill: Path) -> dict:
    """{rule_id: class} from coverage.tsv (class: code, app, judgment, not-applicable)."""
    out: dict = {}
    for row in read_text(skill / "coverage.tsv").split("\n"):
        parts = row.split("\t")
        if len(parts) >= 2 and RULE_ID.fullmatch(parts[0]):
            out[parts[0]] = parts[1].strip()
    return out


def page_changes(old_dir: Path, new_dir: Path) -> dict:
    """{'added': [...], 'changed': [...], 'removed': [...]} of page files (hig/ and app-review/)."""
    def files(root: Path) -> dict:
        out = {}
        for sub in ("hig", "app-review"):
            for path in sorted((root / sub).glob("*.md")) if (root / sub).exists() else []:
                out[f"{sub}/{path.name}"] = path.read_bytes()
        return out
    old, new = files(old_dir), files(new_dir)
    return {"added": sorted(set(new) - set(old)),
            "changed": sorted(k for k in set(old) & set(new) if old[k] != new[k]),
            "removed": sorted(set(old) - set(new))}


def suspended_checks(touched: set, removed: set, citations: dict) -> dict:
    """{check_id: [(id, 'changed'|'removed'), ...]} for checks citing a touched rule or section."""
    out = {}
    for check, refs in citations.items():
        hits = sorted(set(refs) & touched)
        if hits:
            out[check] = [(r, "removed" if r in removed else "changed") for r in hits]
    return out


def pending_section(date: str, suspended: dict, others: dict, uncovered: list, where: dict) -> str | None:
    """Rule IDs only (with file:line), never Apple's text, and capped, so the file stays small."""
    if not suspended and not others and not uncovered:
        return None
    lines = [f"## Refresh {date}", ""]
    if suspended:
        lines += ["### Suspended checks (Apple changed or removed a rule they enforce)", ""]
        for check, hits in sorted(suspended.items()):
            lines.append(f"- {check}: " + ", ".join(f"`{r}` ({state})" for r, state in hits))
        lines.append("")
    if others:
        lines += ["### Other files citing changed or removed rules", ""]
        for file, hits in sorted(others.items()):
            lines.append(f"- {file}: " + ", ".join(f"`{r}` ({state})" for r, state in hits))
        lines.append("")
    if uncovered:
        lines += ["### New Apple rules not yet covered", ""]
        lines += [f"- `{r}` ({where.get(r, '')})" for r in uncovered[:PENDING_LIST_CAP]]
        if len(uncovered) > PENDING_LIST_CAP:
            lines.append(f"- … and {len(uncovered) - PENDING_LIST_CAP} more: run `python3 scripts/check.py` and `--gaps <file>`")
        lines.append("")
    return "\n".join(lines)


def changelog_entry(date: str, pages: dict, diff: RuleDiff, suspended: dict, notes: list = ()) -> str:
    def names(items: list) -> str:
        shown = ", ".join(i.split("/", 1)[-1].removesuffix(".md") for i in items[:12])
        return shown + (f" and {len(items) - 12} more" if len(items) > 12 else "")
    lines = [f"## {date}: Apple refresh", ""]
    for kind in ("changed", "added", "removed"):
        if pages[kind]:
            lines.append(f"- Pages {kind} ({len(pages[kind])}): {names(pages[kind])}")
    lines.append(f"- Rules: {len(diff.added)} added, {len(diff.changed)} changed, {len(diff.removed)} removed")
    if suspended:
        lines.append(f"- Checks suspended until repaired: {', '.join(sorted(suspended))}")
    lines += [f"- Note: {n}" for n in notes]
    return "\n".join(lines) + "\n"


def prepend_entry(path: Path, title: str, entry: str) -> None:
    """Insert `entry` right after the file's title block (newest first). Written atomically."""
    text = read_text(path) or f"# {title}\n\n"
    head, sep, rest = text.partition("\n## ")
    body = head.rstrip() + "\n\n" + entry.rstrip() + "\n"
    if sep:
        body += "\n## " + rest
    write_atomic(path, body)
