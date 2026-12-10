"""Run every check's code patterns over a project and list matches by check (audit mode).

Patterns see code only: comments, #Preview blocks, PreviewProvider types and test targets are masked
or skipped, so previews that force dark mode or test fixtures with placeholder text don't raise alarms.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from .checker import SEVERITIES, parse_checks, patterns_of

SKIP_DIRS = {".git", ".build", "build", "DerivedData", "Pods", "Carthage", "checkouts", "SourcePackages",
             "node_modules", ".swiftpm", "fastlane", "vendor", "Preview Content"}
SKIP_DIR_SUFFIXES = (".xcassets", ".xcframework", ".framework", "Tests", "UITests")
# Plist patterns also run on project.pbxproj (INFOPLIST_KEY_<Key> build settings) and PrivacyInfo.xcprivacy.
SUFFIXES = {"Find in code": (".swift",), "Find in plist": (".plist", ".pbxproj", ".xcprivacy")}
_CANONICAL_SEVERITIES = {s.lower(): s for s in SEVERITIES}
_SARIF_LEVEL = {"Critical": "error", "High": "error", "Medium": "warning", "Low": "note"}
_INFOPLIST_KEY = re.compile(r"^\s*\"?INFOPLIST_KEY_(\w+)\"?\s*=\s*(.*?);?\s*$")
_PREVIEW_START = re.compile(r"^\s*#Preview\b|:\s*PreviewProvider\b")
_SDK_PLATFORMS = {"iphoneos": {"iOS", "iPadOS"}, "macosx": {"macOS"}, "watchos": {"watchOS"},
                  "xros": {"visionOS"}, "appletvos": {"tvOS"}}
_PACKAGE_PLATFORMS = {".iOS": {"iOS", "iPadOS"}, ".macOS": {"macOS"}, ".watchOS": {"watchOS"},
                      ".visionOS": {"visionOS"}, ".tvOS": {"tvOS"}, ".macCatalyst": {"iOS", "iPadOS", "macOS"}}
_CANONICAL_PLATFORMS = {"ios": "iOS", "ipados": "iPadOS", "macos": "macOS",
                        "watchos": "watchOS", "tvos": "tvOS", "visionos": "visionOS"}
WINDOW = 12  # lines searched by a multi-line pattern, starting at the current line


def normalize_platforms(names) -> set:
    """Case-insensitive platform names -> canonical Apple names. Raises ValueError on unknown ones."""
    out, unknown = set(), []
    for raw in names:
        key = raw.strip().lower()
        if not key:
            continue
        if key in _CANONICAL_PLATFORMS:
            out.add(_CANONICAL_PLATFORMS[key])
        else:
            unknown.append(raw.strip())
    if unknown:
        raise ValueError(f"unknown platform(s): {', '.join(unknown)} (use iOS, iPadOS, macOS, watchOS)")
    return out


def walk(project: Path) -> list:
    """Every file under `project` (or `[project]` for a single file), skipping build output, dependencies and tests."""
    if not project.exists():
        raise FileNotFoundError(f"no such path: {project}")
    if project.is_file():
        return [project]
    out = []
    for root, dirs, files in os.walk(project):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.endswith(SKIP_DIR_SUFFIXES)]
        out += [Path(root) / f for f in files]
    return sorted(out)


def project_files(project: Path, suffixes: tuple) -> list:
    return [p for p in walk(project) if p.name.endswith(suffixes)]


def detect_platforms(project: Path) -> tuple:
    """(platform names, where they came from) from project.pbxproj SDKROOT values or Package.swift."""
    found: set = set()
    files = walk(project)
    for path in (p for p in files if p.suffix == ".pbxproj"):
        text = path.read_text(encoding="utf-8", errors="replace")
        for sdk in re.findall(r"SDKROOT\s*=\s*\"?(\w+)", text):
            found |= _SDK_PLATFORMS.get(sdk, set())
        for supported in re.findall(r"SUPPORTED_PLATFORMS\s*=\s*\"([^\"]+)\"", text):
            for sdk in supported.split():
                found |= _SDK_PLATFORMS.get(sdk.replace("simulator", "os"), set())  # iphonesimulator -> iphoneos
    if found:
        return found, "project.pbxproj"
    for path in (p for p in files if p.name == "Package.swift"):
        text = path.read_text(encoding="utf-8", errors="replace")
        for key, names in _PACKAGE_PLATFORMS.items():
            if key + "(" in text:
                found |= names
    return (found, "Package.swift") if found else (set(), "")


def check_platforms(check) -> set:
    return {p.strip() for p in re.split(r"[,·]", check.fields.get("Platforms", "")) if p.strip()}


def _plist_view(line: str) -> str:
    """Show an INFOPLIST_KEY build setting the way the key appears in an Info.plist."""
    match = _INFOPLIST_KEY.match(line)
    return f"<key>{match.group(1)}</key> {match.group(2)}" if match else line


def mask_comments(lines: list) -> list:
    """Blank out // and /* */ comments (strings are respected), keeping line numbers."""
    out, depth = [], 0
    for line in lines:
        kept, i, in_string, n = [], 0, False, len(line)
        while i < n:
            if depth:
                if line.startswith("*/", i):
                    depth, i = depth - 1, i + 2
                elif line.startswith("/*", i):
                    depth, i = depth + 1, i + 2
                else:
                    i += 1
                continue
            ch = line[i]
            if in_string:
                kept.append(ch)
                if ch == "\\" and i + 1 < n:
                    kept.append(line[i + 1])
                    i += 2
                    continue
                if ch == '"':
                    in_string = False
                i += 1
                continue
            if ch == '"':
                in_string = True
            elif line.startswith("//", i):
                break
            elif line.startswith("/*", i):
                depth, i = depth + 1, i + 2
                continue
            kept.append(ch)
            i += 1
        out.append("".join(kept))
    return out


def mask_previews(lines: list) -> list:
    """Blank out #Preview { ... } blocks and PreviewProvider types (brace counting)."""
    out, i = list(lines), 0
    while i < len(out):
        if not _PREVIEW_START.search(out[i]):
            i += 1
            continue
        depth, opened = 0, False
        while i < len(out):
            depth += out[i].count("{") - out[i].count("}")
            opened = opened or "{" in out[i]
            out[i] = ""
            i += 1
            if opened and depth <= 0:
                break
    return out


class _Source:
    """One file: the lines shown to the reader, the masked lines patterns run on, and lazy windows."""

    def __init__(self, path: Path):
        try:
            raw = path.read_text(encoding="utf-8", errors="replace").split("\n")
        except OSError:
            raw = []
        if path.suffix == ".pbxproj":
            raw = [_plist_view(l) for l in raw]
            masked = raw
        elif path.suffix == ".swift":
            masked = mask_previews(mask_comments(raw))
        else:
            masked = raw
        self.raw, self.masked, self._windows = raw, masked, {}

    def window(self, index: int) -> str:
        if index not in self._windows:
            self._windows[index] = "\n".join(self.masked[index:index + WINDOW])
        return self._windows[index]


def _compile(patterns: list) -> list:
    """(regex, is_multiline). A pattern starting with (?s) is matched against a 12-line window."""
    return [(re.compile(p), p.startswith("(?s)")) for p in patterns]


def _hit(rx, multiline: bool, source: _Source, index: int) -> bool:
    if not multiline:
        return rx.search(source.masked[index]) is not None
    match = rx.search(source.window(index))
    return match is not None and match.start() <= len(source.masked[index])


def scan_data(project: Path, skill: Path, only: set | None = None, platforms: set | None = None) -> dict:
    """Run patterns and return structured match data. `platforms`: None = detect; empty set = all checks."""
    if not project.exists():
        raise FileNotFoundError(f"no such path: {project}")
    source_of_platforms = "given"
    if platforms is None:
        platforms, source_of_platforms = detect_platforms(project)
    elif platforms:
        platforms = normalize_platforms(platforms)
    all_checks = parse_checks(skill)
    if only:
        wanted = {c.strip().upper() for c in only if c.strip()}
        missing = wanted - {c.id for c in all_checks}
        if missing:
            raise ValueError(f"unknown check(s): {', '.join(sorted(missing))}")
        checks = [c for c in all_checks if c.id in wanted]
    else:
        checks = all_checks
    if platforms:
        checks = [c for c in checks if not check_platforms(c) or check_platforms(c) & platforms]
    checks.sort(key=lambda c: (SEVERITIES.index(c.fields.get("Severity", "Low")) if c.fields.get("Severity") in SEVERITIES else 9, c.id))

    files = walk(project)
    base = project.parent if project.is_file() else project
    by_suffix = {field: [p for p in files if p.name.endswith(suffixes)] for field, suffixes in SUFFIXES.items()}
    scanned_files = len({p for paths in by_suffix.values() for p in paths})
    sources: dict = {}

    def source(path: Path) -> _Source:
        if path not in sources:
            sources[path] = _Source(path)
        return sources[path]

    results = []  # (check, [(rel_file, line_no, text)])
    for check in checks:
        hits = []
        for field in SUFFIXES:
            compiled = _compile(patterns_of(check.fields.get(field, "")))
            if not compiled:
                continue
            for path in by_suffix[field]:
                src = source(path)
                rel = path.relative_to(base).as_posix()
                for index, line in enumerate(src.masked):
                    if not line.strip():
                        continue
                    if any(_hit(rx, multiline, src, index) for rx, multiline in compiled):
                        hits.append((rel, index + 1, src.raw[index].strip()[:160]))
        if hits:
            results.append((check, hits))

    at_location: dict = {}
    for check, hits in results:
        for rel, line_no, _ in hits:
            at_location.setdefault(f"{rel}:{line_no}", []).append(check.id)

    return {
        "project": project,
        "files_scanned": scanned_files,
        "platforms": sorted(platforms),
        "platform_source": source_of_platforms if platforms else "",
        "checks_run": len(checks),
        "results": results,
        "at_location": at_location,
    }


def format_text(data: dict, limit: int = 15) -> str:
    results, at_location = data["results"], data["at_location"]
    report, total = [], 0
    for check, hits in results:
        total += len(hits)
        report.append(f"{check.id} [{check.fields.get('Severity', '?')}] {check.title}: {len(hits)} match(es) ({check.file}:{check.line})")
        report.append(f"  Apple: {check.fields.get('Enforces', '')}")
        if check.fields.get("Confirm"):
            report.append(f"  Confirm: {check.fields['Confirm']}")
        shown = hits[:limit] if limit and limit > 0 else hits
        for rel, line_no, text in shown:
            loc = f"{rel}:{line_no}"
            others = [i for i in at_location[loc] if i != check.id]
            report.append(f"  {loc}: {text}" + (f"   (also {', '.join(others)})" if others else ""))
        if limit and limit > 0 and len(hits) > limit:
            report.append(f"  ... {len(hits) - limit} more")
    platforms = data["platforms"]
    scope = f"platforms {', '.join(platforms)} ({data['platform_source']})" if platforms else "all platforms"
    head = (f"Scanned {data['project']} ({data['files_scanned']} file(s)) for {scope} with {data['checks_run']} checks: "
            f"{total} match(es) at {len(at_location)} location(s). "
            "A match is a lead, not a finding: read it and confirm. One location matched by several checks is one finding.")
    if data["files_scanned"] == 0:
        report.append(f"Note: no .swift, .plist, .pbxproj or .xcprivacy files were found at {data['project']}.")
    return "\n".join([head, ""] + report) + "\n"


def format_json(data: dict, limit: int | None = None) -> str:
    at_location = data["at_location"]
    findings = []
    for check, hits in data["results"]:
        shown = hits[:limit] if limit and limit > 0 else hits
        for rel, line_no, text in shown:
            loc = f"{rel}:{line_no}"
            findings.append({
                "check_id": check.id,
                "severity": check.fields.get("Severity", "Low"),
                "title": check.title,
                "check_file": f"{check.file}:{check.line}",
                "apple": check.fields.get("Enforces", ""),
                "confirm": check.fields.get("Confirm", ""),
                "file": rel,
                "line": line_no,
                "snippet": text,
                "also": [i for i in at_location[loc] if i != check.id],
            })
    payload = {
        "project": str(data["project"]),
        "files_scanned": data["files_scanned"],
        "platforms": data["platforms"],
        "checks_run": data["checks_run"],
        "match_count": sum(len(hits) for _, hits in data["results"]),
        "location_count": len(at_location),
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def format_sarif(data: dict, limit: int | None = None) -> str:
    rules, sarif_results = [], []
    for check, hits in data["results"]:
        sev = check.fields.get("Severity", "Low")
        level = _SARIF_LEVEL.get(sev, "note")
        rules.append({
            "id": check.id,
            "shortDescription": {"text": check.title},
            "fullDescription": {"text": check.fields.get("Apple asks", check.title)},
            "help": {"text": f"Apple: {check.fields.get('Enforces', '')}\nConfirm: {check.fields.get('Confirm', '')}".strip()},
            "defaultConfiguration": {"level": level},
            "properties": {"severity": sev, "platforms": sorted(check_platforms(check))},
        })
        shown = hits[:limit] if limit and limit > 0 else hits
        for rel, line_no, text in shown:
            sarif_results.append({
                "ruleId": check.id,
                "level": level,
                "message": {"text": f"{check.title} ({check.fields.get('Enforces', '')}): {text}"},
                "locations": [{
                    "physicalLocation": {
                        "artifactLocation": {"uri": rel},
                        "region": {"startLine": line_no},
                    }
                }],
            })
    doc = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {
                "driver": {
                    "name": "swiftui-hig",
                    "version": "1.0.0",
                    "informationUri": "https://github.com/ozdemirburak/swiftui-hig-skill",
                    "rules": rules,
                }
            },
            "results": sarif_results,
        }],
    }
    return json.dumps(doc, indent=2, ensure_ascii=False) + "\n"


def exceeds_fail_on(data: dict, threshold: str) -> bool:
    """True if any match meets or exceeds `threshold` severity (Critical, High, Medium, Low)."""
    canonical = _CANONICAL_SEVERITIES.get(threshold.strip().lower())
    if not canonical:
        raise ValueError(f"unknown severity {threshold!r} (use {', '.join(SEVERITIES)})")
    cutoff = SEVERITIES.index(canonical)
    for check, _ in data["results"]:
        sev = check.fields.get("Severity", "Low")
        if sev in SEVERITIES and SEVERITIES.index(sev) <= cutoff:
            return True
    return False


def scan(project: Path, skill: Path, only: set | None = None, limit: int = 15, platforms: set | None = None) -> str:
    """`platforms`: None = detect from the project; empty set = run every check."""
    return format_text(scan_data(project, skill, only=only, platforms=platforms), limit=limit)
