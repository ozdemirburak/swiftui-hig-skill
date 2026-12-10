"""Integrity of the hand-written layer: check format, citations, and coverage of Apple's rules."""
from __future__ import annotations

import re
from pathlib import Path
from typing import NamedTuple

from . import catalog, gates
from .fsutil import read_text
from .diff import RULE_ID, classified_rules
from .index import in_scope

CHECK_LINE = re.compile(r"^### +([A-Z][A-Z0-9]*-\d+) · (.+)$")
FIELD = re.compile(r"^- \*\*(?P<name>[^*:]+):\*\* ?(?P<value>.*)$")
SEVERITIES = ("Critical", "High", "Medium", "Low")
REQUIRED = ("Severity", "Platforms", "Enforces", "Apple asks")
FINDERS = ("Find in code", "Find in plist", "Find in app")
CLASSES = ("code", "app", "judgment", "not-applicable")
_REVERSE_PLATFORMS = {"iOS": "ios", "iPadOS": "ipados", "macOS": "macos", "tvOS": "tvos", "visionOS": "visionos", "watchOS": "watchos"}


class Check(NamedTuple):
    id: str
    title: str
    file: str
    line: int
    fields: dict


def parse_checks(skill: Path) -> list:
    checks = []
    for path in sorted((skill / "checks").glob("*.md")):
        current = None
        for number, line in enumerate(read_text(path).split("\n"), start=1):
            match = CHECK_LINE.match(line)
            if match:
                current = Check(match.group(1), match.group(2).strip(), f"checks/{path.name}", number, {})
                checks.append(current)
                continue
            if line.startswith("## ") or line.startswith("# "):
                current = None
                continue
            field = FIELD.match(line)
            if current and field:
                current.fields[field.group("name").strip()] = field.group("value").strip()
    return checks


def patterns_of(value: str) -> list:
    return re.findall(r"`([^`]+)`", value or "")


def suspended_rule_ids(skill: Path) -> set:
    return set(RULE_ID.findall(read_text(skill / "pending.md")))


def validate(skill: Path, checks: list, rule_ids: set, data: Path | None = None) -> tuple:
    """(problems, suspended citations). Problems fail the check; suspended ones are reported only."""
    data = data or skill
    problems, suspended_hits = [], []
    suspended = suspended_rule_ids(data)
    seen: dict = {}
    for check in checks:
        where = f"{check.file}:{check.line} {check.id}"
        if check.id in seen:
            problems.append(f"{where}: duplicate ID (also {seen[check.id]})")
        seen[check.id] = where
        for name in REQUIRED:
            if not check.fields.get(name):
                problems.append(f"{where}: missing '{name}'")
        if check.fields.get("Severity") and check.fields["Severity"] not in SEVERITIES:
            problems.append(f"{where}: severity must be one of {', '.join(SEVERITIES)}")
        if not any(check.fields.get(f) for f in FINDERS):
            problems.append(f"{where}: needs 'Find in code', 'Find in plist' or 'Find in app'")
        if not any(name.startswith("Fix") for name in check.fields):
            problems.append(f"{where}: needs at least one 'Fix (...)'")
        cited = RULE_ID.findall(check.fields.get("Enforces", ""))
        if not cited:
            problems.append(f"{where}: 'Enforces' cites no rule ID")
        for rule in cited:
            if rule not in rule_ids:
                (suspended_hits if rule in suspended else problems).append(f"{where}: unknown rule {rule}")
        for name in ("Find in code", "Find in plist"):
            for pattern in patterns_of(check.fields.get(name, "")):
                try:
                    re.compile(pattern)
                except re.error as error:
                    problems.append(f"{where}: bad regex {pattern!r}: {error}")
    for doc in [skill / "SKILL.md", *sorted((skill / "workflows").glob("*.md")), data / "lessons.md"]:
        if not doc.exists():
            continue
        for number, line in enumerate(doc.read_text(encoding="utf-8").split("\n"), start=1):
            for rule in RULE_ID.findall(line):
                if rule not in rule_ids and rule not in suspended:
                    problems.append(f"{doc.name}:{number}: unknown rule {rule}")
            for ref in re.findall(r"\b((?:hig|app-review)/[a-z0-9.-]+\.md)\b", line):
                if not (data / "apple" / ref).exists():
                    problems.append(f"{doc.name}:{number}: no such file apple/{ref}")
    for rule, cls in classified_rules(skill).items():
        if cls not in CLASSES:
            problems.append(f"coverage.tsv: {rule} has class {cls!r}; use one of {', '.join(CLASSES)}")
        if rule not in rule_ids and rule not in suspended:
            problems.append(f"coverage.tsv: unknown rule {rule}")
    return problems, suspended_hits


def _scoped_files(apple: Path) -> set:
    scoped = set()
    for path in (apple / "hig").glob("*.md"):
        head = path.read_text(encoding="utf-8")[:800]
        match = re.search(r"^> Platforms: (.*)$", head, re.M)
        codes = [_REVERSE_PLATFORMS[p.strip()] for p in (match.group(1).split(",") if match else []) if p.strip() in _REVERSE_PLATFORMS]
        if in_scope(path.stem, codes):
            scoped.add(f"hig/{path.name}")
    scoped |= {f"app-review/{p.name}" for p in (apple / "app-review").glob("*.md")}
    return scoped


def coverage(skill: Path, rules: list, checks: list, data: Path | None = None) -> dict:
    scoped_files = _scoped_files((data or skill) / "apple")
    scoped = [r for r in rules if r.file in scoped_files]
    enforced = {rule for c in checks for rule in RULE_ID.findall(c.fields.get("Enforces", ""))}
    classes = classified_rules(skill)
    by_page: dict = {}
    counts = {"in_scope": len(scoped), "enforced": 0, "judgment": 0, "not-applicable": 0, "planned": 0, "unclassified": 0}
    for rule in scoped:
        if rule.id in enforced:
            counts["enforced"] += 1
        elif classes.get(rule.id) in ("judgment", "not-applicable"):
            counts[classes[rule.id]] += 1
        elif classes.get(rule.id) in ("code", "app"):
            counts["planned"] += 1
            by_page[rule.file] = by_page.get(rule.file, 0) + 1
        else:
            counts["unclassified"] += 1
            by_page[rule.file] = by_page.get(rule.file, 0) + 1
    counts["top_gaps"] = sorted(by_page.items(), key=lambda kv: -kv[1])[:12]
    return counts


def gaps(skill: Path, rules: list, checks: list, file: str) -> list:
    enforced = {rule for c in checks for rule in RULE_ID.findall(c.fields.get("Enforces", ""))}
    classes = classified_rules(skill)
    return [r for r in rules if r.file == file and r.id not in enforced and classes.get(r.id) not in ("judgment", "not-applicable")]


def section_refs(apple: Path) -> set:
    """Valid whole-section citations, hig:<page>#<anchor>, for guidance that has no bold rule sentence."""
    return {f"hig:{h.file[4:-3]}#{h.anchor}" for h in catalog.read_headings(apple / "headings.tsv") if h.file.startswith("hig/")}


def run(skill: Path, gaps_for: str | None = None, limits: gates.Limits = gates.Limits(), data: Path | None = None) -> int:
    data = data or skill
    apple = data / "apple"
    if not (apple / "meta.json").exists():
        print("Apple's guidelines haven't been downloaded yet. Run: python3 scripts/update.py")
        return 1
    problems = [f"apple/: {p}" for p in gates.check_apple_layer(apple, None, limits)]
    rules = catalog.read_rules(apple / "rules.tsv")
    checks = parse_checks(skill)
    hand_problems, suspended = validate(skill, checks, {r.id for r in rules} | section_refs(apple), data)
    problems += hand_problems
    if gaps_for:
        gaps_for = gaps_for[len("apple/"):] if gaps_for.startswith("apple/") else gaps_for
        for rule in gaps(skill, rules, checks, gaps_for):
            print(f"{rule.id}\t{rule.file}:{rule.line}\t{rule.text}")
        return 0
    stats = coverage(skill, rules, checks, data)
    refreshed = read_text(data / ".last-refresh").strip()
    if refreshed:
        print(f"Apple copy last refreshed: {refreshed}")
    print(f"Checks: {len(checks)} in {len(list((skill / 'checks').glob('*.md')))} files")
    print(f"In-scope Apple rules: {stats['in_scope']}")
    print(f"  enforced by checks: {stats['enforced']}")
    print(f"  judgment only: {stats['judgment']}, not applicable: {stats['not-applicable']}")
    print(f"  checkable but no check yet: {stats['planned']}, not yet classified: {stats['unclassified']}")
    if stats["top_gaps"]:
        print("  most open rules: " + ", ".join(f"{f} ({n})" for f, n in stats["top_gaps"]))
    for hit in suspended:
        print(f"SUSPENDED {hit}")
    for problem in problems:
        print(f"PROBLEM {problem}")
    print("OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0
