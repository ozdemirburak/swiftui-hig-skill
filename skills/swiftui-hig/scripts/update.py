#!/usr/bin/env python3
"""Download or refresh the local copy of Apple's design guidance from developer.apple.com.

Usage: python3 scripts/update.py [--data DIR] [--accept-large-change] [--cache DIR] [--concurrency N]

  --data DIR              where Apple's copy, lessons.md, pending.md and CHANGELOG.md live. Plugin installs
                          pass "${CLAUDE_PLUGIN_DATA}"; empty or unset means this skill's own folder
  --accept-large-change   let a refresh through even if many rules disappear at once (a real Apple rewrite)
  --cache DIR             reuse raw downloads from this folder (development only)
  --concurrency N         pages downloaded in parallel (default 2)

If a download fails, the pages already fetched are kept for a day in .cache/download inside the data
folder, so running the same command again resumes it.

Exit codes: 0 done, 1 refresh failed (current copy kept), 2 another run is in progress.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from higkit import gates, net, updater  # noqa: E402
from higkit.paths import SKILL, data_dir, ensure_data  # noqa: E402

RESUME_MAX_AGE = 24 * 3600  # a failed download can be resumed within a day; older pieces are fetched again


def cached(fetch, cache_dir: Path, max_age: float | None = None):
    def wrapper(url: str):
        key = cache_dir / hashlib.sha1(url.encode()).hexdigest()
        if key.exists() and (max_age is None or time.time() - key.stat().st_mtime < max_age):
            return key.read_bytes()
        body = fetch(url)
        cache_dir.mkdir(parents=True, exist_ok=True)
        tmp = key.with_suffix(".tmp")
        tmp.write_bytes(body)
        tmp.replace(key)
        return body
    return wrapper


def main() -> int:
    parser = argparse.ArgumentParser(description="Refresh the local copy of Apple's design guidance.")
    parser.add_argument("--data", help="data folder (default: this skill's folder)")
    parser.add_argument("--accept-large-change", action="store_true", help="allow a refresh that removes many rules")
    parser.add_argument("--cache", type=Path, help="reuse raw downloads from this folder (development only)")
    parser.add_argument("--concurrency", type=int, default=2, help="pages downloaded in parallel (default 2)")
    args = parser.parse_args()

    data = data_dir(args.data)
    ensure_data(data)
    resume_dir = data / ".cache" / "download"
    print(f"Data folder: {data}")

    if args.cache:
        fetch_bytes = cached(net.fetch, args.cache.resolve())
    else:
        # Keep what was downloaded until the refresh succeeds, so a dropped connection costs one rerun,
        # not the whole download again.
        fetch_bytes = cached(net.fetch, resume_dir, RESUME_MAX_AGE)

    def fetch_json(url: str) -> dict:
        return json.loads(fetch_bytes(url).decode("utf-8"))

    limits = gates.LARGE_CHANGE if args.accept_large_change else gates.Limits()
    code = updater.run_update(SKILL, fetch_json, fetch_bytes, concurrency=args.concurrency, limits=limits, data=data)
    if code == 0 and not args.cache:
        shutil.rmtree(resume_dir, ignore_errors=True)
        try:
            resume_dir.parent.rmdir()  # .cache, if nothing else is in it
        except OSError:
            pass
    elif code == 1 and not args.cache and resume_dir.exists():
        print("Downloaded pages are kept for a day: run the same command again to resume.")
    return code


if __name__ == "__main__":
    sys.exit(main())
