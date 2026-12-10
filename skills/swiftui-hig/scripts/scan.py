#!/usr/bin/env python3
"""Audit helper: run every check's search patterns over a Swift project or file.

Usage: python3 scripts/scan.py /path/to/project-or-file [--check TYPE-01,A11Y-02] [--limit 15]
                               [--platform iOS,macOS|all] [--format text|json|sarif] [--fail-on Critical]

Platforms are detected from project.pbxproj (SDKROOT) or Package.swift; checks for other platforms are skipped.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from higkit.scan import exceeds_fail_on, format_json, format_sarif, format_text, scan_data  # noqa: E402

SKILL = Path(__file__).resolve().parent.parent

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("project", type=Path, help="project directory or single .swift/.plist/.xcprivacy file")
    parser.add_argument("--check", help="comma-separated check IDs")
    parser.add_argument("--limit", type=int, default=None, help="matches shown per check (default 15 for text, unlimited for json/sarif)")
    parser.add_argument("--platform", help="comma-separated platform names (iOS, iPadOS, macOS, watchOS), or 'all'")
    parser.add_argument("--format", choices=["text", "json", "sarif"], default="text", help="output format (default text)")
    parser.add_argument("--fail-on", metavar="SEVERITY", help="exit 1 if any match has this severity or higher (Critical, High, Medium, Low)")
    args = parser.parse_args()
    only = {c.strip() for c in args.check.split(",") if c.strip()} if args.check else None
    platforms = None
    if args.platform:
        platforms = set() if args.platform.lower() == "all" else {p.strip() for p in args.platform.split(",") if p.strip()}
    try:
        data = scan_data(args.project.resolve(), SKILL, only=only, platforms=platforms)
        if args.format == "json":
            sys.stdout.write(format_json(data, limit=args.limit))
        elif args.format == "sarif":
            sys.stdout.write(format_sarif(data, limit=args.limit))
        else:
            sys.stdout.write(format_text(data, limit=15 if args.limit is None else args.limit))
        if args.fail_on and exceeds_fail_on(data, args.fail_on):
            sys.exit(1)
    except (FileNotFoundError, ValueError) as error:
        sys.exit(str(error))
