#!/usr/bin/env python3
"""Verify the local copy against Apple's live data.

For every page, any word of 4+ letters in the Markdown that never occurs in Apple's source for
that page is reported (a sign of text that did not come from Apple). Generated header lines are
ignored. Pass = no such words anywhere. Exit 1 otherwise.

Usage: python3 scripts/verify_mirror.py [--data DIR] [--only slug1,slug2]
"""
import argparse
import html
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from higkit import asrg, hig, net  # noqa: E402
from higkit.paths import data_dir  # noqa: E402

HEADER = re.compile(r"^> (Source|Section|Platforms|Apple last changed): ")
WORD = re.compile(r"[a-z]{4,}")


def words(text: str) -> set:
    return set(WORD.findall(text.lower()))


def markdown_words(markdown: str) -> set:
    kept = [l for l in markdown.split("\n") if not HEADER.match(l)]
    text = "\n".join(kept)
    text = re.sub(r"\]\([^)]*\)", "]", text)          # link targets
    text = re.sub(r"<https?://[^>]*>", "", text)
    return words(text)


def check_page(path: Path):
    try:
        source = net.fetch(hig.data_url(path.stem)).decode("utf-8")
    except Exception as error:  # report and continue
        return path.name, None, str(error)
    novel = markdown_words(path.read_text(encoding="utf-8")) - words(source)
    return path.name, sorted(novel), None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", help="comma-separated page slugs")
    parser.add_argument("--data", help="data folder (default: this skill's folder)")
    args = parser.parse_args()
    apple = data_dir(args.data) / "apple"
    if not (apple / "meta.json").exists():
        print("Apple's guidelines haven't been downloaded yet. Run: python3 scripts/update.py", file=sys.stderr)
        return 1
    pages = sorted((apple / "hig").glob("*.md"))
    if args.only:
        wanted = set(args.only.split(","))
        pages = [p for p in pages if p.stem in wanted]
        if not pages:
            print(f"No matching HIG pages for --only {args.only!r}", file=sys.stderr)
            return 1
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(check_page, pages))
    failures = 0
    for name, novel, error in results:
        if error:
            failures += 1
            print(f"ERROR hig/{name}: {error}")
        elif novel:
            failures += 1
            print(f"NOVEL hig/{name}: {' '.join(novel[:40])}")
    if not args.only:
        source = html.unescape(re.sub(r"<[^>]+>", " ", net.fetch(asrg.ASRG_URL).decode("utf-8", "replace")))
        source_words = words(source)
        for path in sorted((apple / "app-review").glob("*.md")):
            novel = markdown_words(path.read_text(encoding="utf-8")) - source_words
            if novel:
                failures += 1
                print(f"NOVEL app-review/{path.name}: {' '.join(sorted(novel)[:40])}")
    print(f"checked {len(pages)} HIG pages" + ("" if args.only else " and the App Store Review Guidelines") +
          f": {'PASS' if not failures else f'{failures} file(s) to look at'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
