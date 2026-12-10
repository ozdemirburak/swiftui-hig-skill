#!/usr/bin/env python3
"""Print checks without opening whole check files.

Usage: python3 scripts/show.py A11Y-01 CTRL-05      # the full text of those checks
       python3 scripts/show.py --list [--platform macOS] [--file controls] [--severity Critical] [--search sheet]
                                                    # one line per check: ID, severity, platforms, title, file:line
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from higkit.checker import SEVERITIES, parse_checks  # noqa: E402
from higkit.fsutil import read_text  # noqa: E402
from higkit.scan import check_platforms, normalize_platforms  # noqa: E402

SKILL = Path(__file__).resolve().parent.parent
_CANONICAL_SEVERITIES = {s.lower(): s for s in SEVERITIES}


def block(check) -> str:
    lines = read_text(SKILL / check.file).split("\n")
    end = check.line
    while end < len(lines) and not lines[end].startswith(("### ", "## ", "# ")):
        end += 1
    return "\n".join(lines[check.line - 1:end]).rstrip() + "\n"


def _normalize_severities(raw: str) -> set:
    out, bad = set(), []
    for part in raw.split(","):
        key = part.strip().lower()
        if not key:
            continue
        if key in _CANONICAL_SEVERITIES:
            out.add(_CANONICAL_SEVERITIES[key])
        else:
            bad.append(part.strip())
    if bad:
        raise ValueError(f"unknown severity: {', '.join(bad)} (use {', '.join(SEVERITIES)})")
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("ids", nargs="*")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--platform", help="comma-separated platform names (iOS, iPadOS, macOS, watchOS)")
    parser.add_argument("--file", help="only checks from checks/<name>.md")
    parser.add_argument("--severity", help="comma-separated severities (Critical, High, Medium, Low)")
    parser.add_argument("--search", help="case-insensitive keyword filter across ID, title, Apple asks and Confirm")
    args = parser.parse_args()
    checks = parse_checks(SKILL)
    if args.list or not args.ids:
        platforms = None
        if args.platform:
            try:
                platforms = normalize_platforms(args.platform.split(","))
            except ValueError as error:
                sys.exit(str(error))
        severities = None
        if args.severity:
            try:
                severities = _normalize_severities(args.severity)
            except ValueError as error:
                sys.exit(str(error))
        if args.file:
            wanted_file = args.file[:-3] if args.file.endswith(".md") else args.file
            available = sorted({Path(c.file).stem for c in checks})
            if wanted_file not in available:
                sys.exit(f"no such check file {args.file!r}; available: {', '.join(available)}")
        else:
            wanted_file = None
        needle = args.search.lower() if args.search else None
        for c in checks:
            if platforms and not (check_platforms(c) & platforms):
                continue
            if wanted_file and Path(c.file).stem != wanted_file:
                continue
            if severities and c.fields.get("Severity") not in severities:
                continue
            if needle:
                haystack = " ".join((c.id, c.title, c.fields.get("Apple asks", ""), c.fields.get("Confirm", ""))).lower()
                if needle not in haystack:
                    continue
            print(f"{c.id}\t{c.fields.get('Severity', '?')}\t{c.fields.get('Platforms', '')}\t{c.title}\t{c.file}:{c.line}")
        sys.exit(0)
    wanted = {i.upper() for i in args.ids}
    found = [c for c in checks if c.id in wanted]
    for c in found:
        sys.stdout.write(block(c) + "\n")
    missing = wanted - {c.id for c in found}
    if missing:
        sys.exit(f"no such check: {', '.join(sorted(missing))}")
