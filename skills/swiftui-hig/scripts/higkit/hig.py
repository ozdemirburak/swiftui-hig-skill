"""Find every page of Apple's Human Interface Guidelines from its section index."""
from __future__ import annotations

import re
from typing import Callable, NamedTuple

DATA_BASE = "https://developer.apple.com/tutorials/data/design/human-interface-guidelines"
SECTIONS = ("getting-started", "foundations", "patterns", "components", "inputs", "technologies")
_SLUG = re.compile(r"^/design/human-interface-guidelines/([a-z0-9-]+)$")


class PageRef(NamedTuple):
    slug: str
    title: str
    section_path: tuple


def data_url(slug: str) -> str:
    return f"{DATA_BASE}/{slug}.json"


def listed(collection: dict) -> list:
    """(slug, title, role) for every HIG page a collection lists, in Apple's order."""
    refs = collection.get("references") or {}
    out = []
    for section in collection.get("topicSections") or []:
        for ident in section.get("identifiers") or []:
            ref = refs.get(ident) or {}
            match = _SLUG.match(ref.get("url") or "")
            if match:
                out.append((match.group(1), ref.get("title") or match.group(1), ref.get("role")))
    return out


def crawl(fetch_json: Callable[[str], dict]) -> list:
    """Every page under the six top-level sections (following collection groups), deduplicated."""
    pages: list = []
    seen: set = set()

    def visit(slug: str, path: tuple, depth: int) -> None:
        doc = fetch_json(data_url(slug))
        here = path + ((doc.get("metadata") or {}).get("title") or slug,)
        entries = listed(doc)
        if depth == 0 and not entries:
            raise ValueError(f"HIG section {slug!r} lists no pages; Apple's index format may have changed")
        for child, title, role in entries:
            if role == "collectionGroup" and depth < 3:
                visit(child, here, depth + 1)
            elif child not in seen:
                seen.add(child)
                pages.append(PageRef(child, title, here))

    for section in SECTIONS:
        visit(section, (), 0)
    if not pages:
        raise ValueError("Apple's HIG index listed no pages; its data format may have changed")
    return pages
