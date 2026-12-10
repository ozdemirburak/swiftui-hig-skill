"""Safety gates for a freshly built Apple layer. Hand-written files are deliberately not checked here,
so a change on Apple's side can never block a refresh. What the gates catch is a broken build:
a format change, a truncated download or a section that came back empty."""
from __future__ import annotations

import json
from pathlib import Path
from typing import NamedTuple

from . import catalog
from .fsutil import read_text

COUNTED = ("hig_pages", "rules", "hig_rules", "asrg_rules", "asrg_files", "headings")


class Limits(NamedTuple):
    min_pages: int = 100
    min_rules: int = 800
    min_asrg_files: int = 5
    min_asrg_bytes: int = 300
    max_drop: float = 0.10       # any count in COUNTED may fall by at most this share
    max_churn: float = 0.05      # share of previous rule IDs allowed to disappear in one refresh
    churn_floor: int = 25        # ...or at least this many


LARGE_CHANGE = Limits(max_drop=1.0, max_churn=1.0)  # --accept-large-change, for a real WWDC rewrite


def check_apple_layer(apple: Path, previous_meta: dict | None = None, limits: Limits = Limits(),
                      previous_ids: set | None = None) -> list:
    problems: list = []

    def add(message: str) -> None:
        if len(problems) < 25:
            problems.append(message)

    try:
        meta = json.loads((apple / "meta.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ["meta.json is missing or unreadable"]

    hig_files = sorted((apple / "hig").glob("*.md"))
    if len(hig_files) != meta.get("hig_pages"):
        add(f"meta.json says {meta.get('hig_pages')} HIG pages but hig/ has {len(hig_files)}")
    if len(hig_files) < limits.min_pages:
        add(f"only {len(hig_files)} HIG pages (expected at least {limits.min_pages})")
    for path in hig_files:
        text = read_text(path)
        body = text.split("\n---\n", 1)[-1]
        if not text.startswith("# ") or "> Source: <" not in text[:600] or len(body.strip()) < 200:
            add(f"hig/{path.name} is empty or malformed")

    asrg_files = sorted((apple / "app-review").glob("*.md"))
    if len(asrg_files) < limits.min_asrg_files:
        add(f"only {len(asrg_files)} App Review files (expected at least {limits.min_asrg_files})")
    for path in asrg_files:
        if path.stat().st_size < limits.min_asrg_bytes:
            add(f"app-review/{path.name} is suspiciously small ({path.stat().st_size} bytes)")

    rules = catalog.read_rules(apple / "rules.tsv")
    if len(rules) != meta.get("rules"):
        add(f"meta.json says {meta.get('rules')} rules but rules.tsv has {len(rules)}")
    if len(rules) < limits.min_rules:
        add(f"only {len(rules)} rules (expected at least {limits.min_rules})")
    ids = [r.id for r in rules]
    if len(ids) != len(set(ids)):
        add("rules.tsv has duplicate IDs")
    cache: dict = {}

    def lines_of(file: str) -> list:
        if file not in cache:
            cache[file] = read_text(apple / file).split("\n")
        return cache[file]

    for rule in rules:
        lines = lines_of(rule.file)
        # The period may sit outside the bold on the page (**Multiple windows**.), so compare without it.
        expected = rule.text.rstrip(".?!")[:20] if rule.id.startswith("hig:") else rule.id.split(":", 1)[1]
        if not (0 < rule.line <= len(lines)) or expected not in lines[rule.line - 1]:
            add(f"rule {rule.id} does not match {rule.file}:{rule.line}")

    heading_rows = catalog.read_headings(apple / "headings.tsv")
    if not heading_rows:
        add("headings.tsv is missing or empty")
    for h in heading_rows:
        lines = lines_of(h.file)
        if not (0 < h.start <= h.end <= len(lines)) or not lines[h.start - 1].startswith("#"):
            add(f"headings.tsv row for {h.file}:{h.start} is out of range")
    if meta.get("headings") is not None and len(heading_rows) != meta["headings"]:
        add(f"meta.json says {meta['headings']} headings but headings.tsv has {len(heading_rows)}")

    index = read_text(apple / "index.md")
    if not index:
        add("index.md is missing")
    else:
        for path in hig_files:
            if f"`hig/{path.name}`" not in index:
                add(f"index.md does not list hig/{path.name}")

    if previous_meta:
        for key in COUNTED:
            old, new = previous_meta.get(key) or 0, meta.get(key) or 0
            if old and new < old * (1 - limits.max_drop):
                add(f"{key} dropped from {old} to {new} (more than {int(limits.max_drop * 100)}%)")
    if previous_ids:
        gone = set(previous_ids) - set(ids)
        if len(gone) > max(limits.churn_floor, limits.max_churn * len(previous_ids)):
            add(f"{len(gone)} of {len(previous_ids)} rule IDs would disappear; Apple's format may have changed "
                "(if Apple really rewrote the guidelines, run update.py --accept-large-change)")
    return problems
