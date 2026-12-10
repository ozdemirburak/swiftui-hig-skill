"""The refresh: build the Apple layer in staging, gate it, swap it in, record what changed.

Guarantees, whatever happens (bad download, format change, full disk, crash):
the current copy in apple/ stays complete, and a failure is written to CHANGELOG.md and logged.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import shutil
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Callable

from . import asrg, catalog, diff, gates, hig
from .fsutil import read_text, write_atomic
from .index import PageInfo, in_scope, render_index
from .net import FetchError
from .render import platforms_of, plain_abstract, render_page

LOCK_MAX_AGE = 3 * 3600
MAX_MISSING_PAGES = 2  # pages that may 404 in one refresh before it counts as a failure


def build_apple_layer(out: Path, fetch_json: Callable, fetch_bytes: Callable, concurrency: int = 2, log=print) -> dict:
    """Download everything and write the complete Apple layer into `out`. Returns meta."""
    if out.exists():
        shutil.rmtree(out)
    (out / "hig").mkdir(parents=True)
    (out / "app-review").mkdir()

    refs = hig.crawl(fetch_json)
    log(f"HIG index lists {len(refs)} pages")

    GONE, LATER = object(), object()

    def get(ref):
        try:
            return fetch_json(hig.data_url(ref.slug))
        except FetchError as error:
            return GONE if error.status in (404, 410) else LATER

    with ThreadPoolExecutor(max_workers=max(1, concurrency)) as pool:
        docs = list(pool.map(get, refs))
    # Pages whose connection kept dropping get a second, sequential round once the rest are in;
    # a flaky moment shouldn't sink a whole refresh.
    retry = [i for i, d in enumerate(docs) if d is LATER]
    if retry:
        log(f"Retrying {len(retry)} page(s) whose download kept failing: {', '.join(refs[i].slug for i in retry)}")
    for i in retry:
        docs[i] = get(refs[i])
        if docs[i] is LATER:
            raise FetchError(f"could not download {hig.data_url(refs[i].slug)} after two rounds of retries")
    docs = [None if d is GONE else d for d in docs]
    missing = [r.slug for r, d in zip(refs, docs) if d is None]
    if len(missing) > MAX_MISSING_PAGES:
        raise ValueError(f"{len(missing)} pages are missing on Apple's site: {', '.join(missing[:10])}")
    pairs = [(r, d) for r, d in zip(refs, docs) if d is not None]
    local = {r.slug for r, _ in pairs}

    pages, all_headings, rules, taken = [], [], [], set()
    for ref, doc in pairs:
        markdown = render_page(doc, ref.slug, ref.section_path, local)
        file = f"hig/{ref.slug}.md"
        (out / file).write_text(markdown, encoding="utf-8")
        custom = (doc.get("metadata") or {}).get("customMetadata") or {}
        platforms = tuple(platforms_of(doc))
        pages.append(PageInfo(ref.slug, (doc.get("metadata") or {}).get("title") or ref.title,
                              ref.section_path, platforms, custom.get("alert-date") or "", plain_abstract(doc)))
        all_headings += catalog.headings(file, markdown)
        rules += catalog.hig_rules(ref.slug, file, markdown, taken)

    sections = asrg.parse(fetch_bytes(asrg.ASRG_URL).decode("utf-8", "replace"))
    for section in sections:
        file = f"app-review/{section.stem}.md"
        markdown = asrg.render_section(section)
        (out / file).write_text(markdown, encoding="utf-8")
        all_headings += catalog.headings(file, markdown)
        rules += catalog.asrg_rules(file, markdown, taken)

    catalog.write_headings(all_headings, out / "headings.tsv")
    catalog.write_rules(rules, out / "rules.tsv")
    (out / "index.md").write_text(render_index(pages, [(s.stem, s.title) for s in sections], len(rules)), encoding="utf-8")
    meta = {"format": 2, "hig_pages": len(pages), "in_scope_pages": sum(1 for p in pages if in_scope(p.slug, p.platforms)),
            "asrg_files": len(sections), "rules": len(rules),
            "hig_rules": sum(1 for r in rules if r.id.startswith("hig:")),
            "asrg_rules": sum(1 for r in rules if r.id.startswith("asrg:")),
            "headings": len(all_headings)}
    if missing:
        meta["missing_pages"] = missing
    (out / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    log(f"Built {len(pages)} pages, {len(sections)} App Review files, {len(rules)} rules")
    return meta


def _visible(path: Path, root: Path) -> bool:
    return not any(part.startswith(".") for part in path.relative_to(root).parts)


def _same_layer(a: Path, b: Path) -> bool:
    """Same generated content? Ignores dot files (.DS_Store, tool folders) and rules.previous.tsv."""
    def snapshot(root: Path) -> dict:
        return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*")
                if p.is_file() and _visible(p, root) and p.name != "rules.previous.tsv"}
    return a.exists() and b.exists() and snapshot(a) == snapshot(b)


def _remove(path: Path) -> None:
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    else:
        path.unlink()


def _recover(apple: Path, old: Path) -> None:
    """Put the previous copy back from `old` after an interrupted swap.
    `old/.complete` means every visible entry now in apple/ came from staging and can go."""
    apple.mkdir(exist_ok=True)
    if (old / ".complete").exists():
        for child in list(apple.iterdir()):
            if not child.name.startswith("."):
                _remove(child)
    for child in sorted(old.iterdir()):
        if not child.name.startswith(".") and not (apple / child.name).exists():
            child.rename(apple / child.name)
    shutil.rmtree(old)


def _swap_in(staging: Path, apple: Path, old: Path) -> None:
    """Replace apple/'s visible contents with staging's, entry by entry (the folder itself stays put,
    so nothing that lives inside it is disturbed). Recoverable at every step, even after a crash."""
    apple.mkdir(exist_ok=True)
    if old.exists():
        _recover(apple, old)
    old.mkdir()
    try:
        for name in sorted(c.name for c in apple.iterdir() if not c.name.startswith(".")):
            (apple / name).rename(old / name)
        (old / ".complete").touch()
        for child in sorted(staging.iterdir()):
            child.rename(apple / child.name)
    except OSError:
        _recover(apple, old)
        raise
    trash = old.with_name(".apple-trash")
    if trash.exists():
        shutil.rmtree(trash)
    old.rename(trash)
    shutil.rmtree(trash)


def _pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _acquire_lock(lock: Path) -> bool:
    if lock.exists():
        try:
            pid = int(read_text(lock).strip() or "0")
        except ValueError:
            pid = 0
        if time.time() - lock.stat().st_mtime > LOCK_MAX_AGE or not pid or not _pid_alive(pid):
            lock.unlink()
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return False
    os.write(fd, str(os.getpid()).encode())
    os.close(fd)
    return True


def _previous_rows(apple: Path, staging: Path, skill: Path, old_rules: dict, new_rules: dict) -> None:
    """rules.previous.tsv = the catalog before the latest rule change, plus any older rows that
    pending.md still needs for an unfinished repair."""
    previous = apple / "rules.previous.tsv"
    if (apple / "rules.tsv").exists() and old_rules and old_rules != new_rules:
        rows = {r.id: r for r in catalog.read_rules(apple / "rules.tsv")}
        still_needed = set(diff.RULE_ID.findall(read_text(skill / "pending.md")))
        for r in catalog.read_rules(previous):
            if r.id in still_needed and r.id not in rows:
                rows[r.id] = r
        catalog.write_rules(list(rows.values()), staging / "rules.previous.tsv")
    elif previous.exists():
        shutil.copy2(previous, staging / "rules.previous.tsv")


def run_update(skill: Path, fetch_json: Callable, fetch_bytes: Callable, *, today: str | None = None,
               concurrency: int = 2, limits: gates.Limits = gates.Limits(), log=print,
               data: Path | None = None) -> int:
    """0 = done (changed or not), 1 = refresh failed and the current copy was kept, 2 = another run holds the lock.
    `skill` holds the checks; `data` (default: the skill folder) receives apple/, CHANGELOG.md, pending.md."""
    skill = skill.resolve()
    data = (data or skill).resolve()
    data.mkdir(parents=True, exist_ok=True)
    lock = data / ".update.lock"
    if not _acquire_lock(lock):
        log("Another update is running; exiting.")
        return 2
    staging = data / ".staging"
    try:
        return _run(skill, data, fetch_json, fetch_bytes, today or dt.date.today().isoformat(), concurrency, limits, log)
    except Exception:  # last resort: never fail silently
        log(traceback.format_exc())
        return 1
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)
        lock.unlink(missing_ok=True)


def _fail(data: Path, today: str, log, problems: list, headline: str) -> int:
    log(f"{headline}:\n  " + "\n  ".join(problems))
    try:
        entry = f"## {today}: {headline}, current copy kept\n\n" + "\n".join(f"- {p}" for p in problems) + "\n"
        diff.prepend_entry(data / "CHANGELOG.md", "Changelog", entry)
    except OSError as error:
        log(f"Could not record the failure: {error}")
    return 1


def _run(skill: Path, data: Path, fetch_json, fetch_bytes, today: str, concurrency: int, limits: gates.Limits, log) -> int:
    apple, staging, old = data / "apple", data / ".staging", data / ".apple-old"
    notes: list = []
    if old.exists():  # a previous run was interrupted mid-swap
        _recover(apple, old)
        notes.append("recovered the previous copy after an interrupted refresh")
        log(notes[-1])

    try:
        meta = build_apple_layer(staging, fetch_json, fetch_bytes, concurrency, log)
        previous_meta = json.loads(read_text(apple / "meta.json")) if (apple / "meta.json").exists() else None
        old_versions = diff.rule_versions(apple / "rules.tsv")
        problems = gates.check_apple_layer(staging, previous_meta, limits, set(old_versions) or None)
    except Exception as error:  # any download or format failure keeps the current copy
        meta, problems = None, [f"{type(error).__name__}: {error}"]
    if problems:
        return _fail(data, today, log, problems + notes, "Refresh failed")

    if _same_layer(staging, apple):
        shutil.rmtree(staging)
        log("No changes on Apple's side.")
        if notes:
            diff.prepend_entry(data / "CHANGELOG.md", "Changelog",
                               f"## {today}: Refresh, no changes on Apple's side\n\n" + "\n".join(f"- Note: {n}" for n in notes) + "\n")
        write_atomic(data / ".last-refresh", dt.datetime.now().isoformat(timespec="seconds") + "\n")
        return 0

    # Work out everything to record before swapping, so a later failure can't lose the record.
    new_versions = diff.rule_versions(staging / "rules.tsv")
    rule_diff = diff.diff_rules(old_versions, new_versions)
    pages = diff.page_changes(apple, staging)
    citations = diff.check_citations(skill)
    others = diff.other_citations(skill, data)
    cited = {r for refs in [*citations.values(), *others.values()] for r in refs}
    old_sections, new_sections = diff.section_digests(apple, cited), diff.section_digests(staging, cited)
    removed = set(rule_diff.removed) | {s for s in old_sections if s not in new_sections}
    touched = set(rule_diff.changed) | removed | {s for s in old_sections if s in new_sections and old_sections[s] != new_sections[s]}
    suspended = diff.suspended_checks(touched, removed, citations)
    other_hits = {f: [(r, "removed" if r in removed else "changed") for r in sorted(set(ids) & touched)]
                  for f, ids in others.items() if set(ids) & touched}
    covered = {r for refs in citations.values() for r in refs} | set(diff.classified_rules(skill))
    new_rows = {r.id: f"{r.file}:{r.line}" for r in catalog.read_rules(staging / "rules.tsv")}
    uncovered = [r for r in rule_diff.added if r not in covered] if old_versions else []
    pending = diff.pending_section(today, suspended, other_hits, uncovered, new_rows)
    changed_anything = any(pages.values()) or any(rule_diff)
    entry = diff.changelog_entry(today, pages, rule_diff, suspended, notes) if changed_anything or notes else None
    _previous_rows(apple, staging, data, old_versions, new_versions)

    try:
        _swap_in(staging, apple, old)
    except OSError as error:
        return _fail(data, today, log, [str(error)] + notes, "Refresh failed while swapping in the new copy")

    if not old_versions:
        message = f"First download: {meta['hig_pages']} HIG pages, {meta['asrg_files']} App Review files, {meta['rules']} rules"
    else:
        message = (f"{len(pages['changed']) + len(pages['added']) + len(pages['removed'])} page(s) changed; "
                   f"{len(rule_diff.added)} rule(s) added, {len(rule_diff.changed)} changed, {len(rule_diff.removed)} removed")
    if suspended:
        message += f"; {len(suspended)} check(s) need repair"
    log(message)  # before writing the record, so the summary is shown even if that fails
    if pending:
        diff.prepend_entry(data / "pending.md", "Pending repairs", pending)
    if entry:
        diff.prepend_entry(data / "CHANGELOG.md", "Changelog", entry)
    write_atomic(data / ".last-refresh", dt.datetime.now().isoformat(timespec="seconds") + "\n")
    return 0
