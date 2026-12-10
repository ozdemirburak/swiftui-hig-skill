#!/usr/bin/env python3
"""Print one Apple API reference page as compact Markdown (needs network access to developer.apple.com).

Usage: python3 scripts/fetch_doc.py swiftui/tabview
       python3 scripts/fetch_doc.py https://developer.apple.com/documentation/swiftui/view/searchable(text:placement:prompt:)
"""
import argparse
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from higkit import net  # noqa: E402
from higkit.render import render_api_doc  # noqa: E402


def data_url(arg: str) -> str:
    path = arg.strip()
    for prefix in ("https://developer.apple.com/documentation/", "/documentation/", "documentation/"):
        if path.startswith(prefix):
            path = path[len(prefix):]
    path = path.split("#", 1)[0].strip("/").lower()
    return "https://developer.apple.com/tutorials/data/documentation/" + urllib.parse.quote(path, safe="/():_-.~") + ".json"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Print one Apple API reference page as compact Markdown "
                                                 "(needs network access to developer.apple.com).")
    parser.add_argument("page", help="a path such as swiftui/tabview, or a developer.apple.com/documentation URL")
    args = parser.parse_args()
    try:
        sys.stdout.write(render_api_doc(net.fetch_json(data_url(args.page))))
    except net.FetchError as error:
        sys.exit(f"Could not fetch {args.page}: {error}")
