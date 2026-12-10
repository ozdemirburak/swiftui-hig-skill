"""Render Apple's DocC render JSON (HIG pages and API reference pages) to Markdown.

Apple's wording is kept as is. Images and videos are dropped, except that an image
inside a table cell keeps its alt text, because the cell would otherwise be empty.
"""
from __future__ import annotations

import re
from typing import Iterable

DEVELOPER = "https://developer.apple.com"
HIG_WEB = DEVELOPER + "/design/human-interface-guidelines"
PLATFORM_NAMES = {"ios": "iOS", "ipados": "iPadOS", "macos": "macOS",
                  "tvos": "tvOS", "visionos": "visionOS", "watchos": "watchOS"}
_HIG_LINK = re.compile(r"^(?:https://developer\.apple\.com)?/design/human-interface-guidelines/([a-z0-9-]+)/?(?:#(.*))?$")


def heading_anchor(text: str, seen: dict | None = None) -> str:
    """GitHub-style anchor. Pass the same `seen` dict for one file to number duplicates (-1, -2)."""
    base = re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")
    if seen is None:
        return base
    count = seen.get(base, 0)
    seen[base] = count + 1
    return base if count == 0 else f"{base}-{count}"


def platforms_of(doc: dict) -> list:
    raw = ((doc.get("metadata") or {}).get("customMetadata") or {}).get("supported-platforms") or ""
    return [p.strip().lower() for p in raw.split(",") if p.strip()]


def pretty_platforms(codes: Iterable[str]) -> str:
    codes = list(codes)
    return ", ".join(PLATFORM_NAMES.get(c, c) for c in codes) if codes else "Not stated by Apple"


def finish(lines: list) -> str:
    text = "\n".join(line.rstrip() for line in lines)
    return re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"


def _wrap(mark: str, text: str) -> str:
    stripped = text.strip()
    if not stripped:
        return ""
    lead = " " if text[:1].isspace() else ""
    trail = " " if text[-1:].isspace() else ""
    return f"{lead}{mark}{stripped}{mark}{trail}"


def _trim(lines: list) -> list:
    while lines and not lines[0]:
        lines = lines[1:]
    while lines and not lines[-1]:
        lines = lines[:-1]
    return lines


class Renderer:
    def __init__(self, doc: dict, local_slugs: Iterable[str] = ()):
        self.refs = doc.get("references") or {}
        self.local = set(local_slugs)
        self.current_level = 1

    # ----- inline ---------------------------------------------------------
    def inline(self, nodes, in_table: bool = False) -> str:
        return "".join(self._inline_node(node, in_table) for node in (nodes or []))

    def _inline_node(self, node: dict, in_table: bool) -> str:
        kind = node.get("type")
        if kind == "text":
            return node.get("text", "")
        if kind == "strong":
            return _wrap("**", self.inline(node.get("inlineContent"), in_table))
        if kind in ("emphasis", "newTerm"):
            return _wrap("*", self.inline(node.get("inlineContent"), in_table))
        if kind == "codeVoice":
            return f"`{node.get('code', '')}`"
        if kind == "reference":
            ident = node.get("identifier", "")
            ref = self.refs.get(ident) or {}
            title = node.get("overridingTitle") or ref.get("title") or ident.rsplit("/", 1)[-1]
            return self.link(title, ref.get("url"))
        if kind == "link":
            title = self.inline(node.get("titleInlineContent"), in_table) or node.get("title") or node.get("destination", "")
            return self.link(title, node.get("destination"))
        if kind == "image":
            return self._image_alt(node.get("identifier", "")) if in_table else ""
        inner = node.get("inlineContent")
        return self.inline(inner, in_table) if inner else node.get("text", "")

    def _image_alt(self, identifier: str) -> str:
        alt = ((self.refs.get(identifier) or {}).get("alt") or "").strip()
        return f"*{alt}*" if alt else ""

    def link(self, title: str, url: str | None) -> str:
        if not url:
            return title
        match = _HIG_LINK.match(url)
        if match:
            slug, anchor = match.group(1), match.group(2)
            if slug in self.local:
                return f"[{title}]({slug}.md" + (f"#{anchor.lower()}" if anchor else "") + ")"
            return f"[{title}]({HIG_WEB}/{slug}" + (f"#{anchor}" if anchor else "") + ")"
        if url.startswith("/"):
            url = DEVELOPER + url
        return f"[{title}]({url})"

    # ----- blocks ---------------------------------------------------------
    def blocks(self, blocks, min_level: int = 2) -> list:
        lines: list = []
        for block in blocks or []:
            lines.extend(self.block(block, min_level))
        return lines

    def block(self, b: dict, min_level: int) -> list:
        kind = b.get("type")
        if kind == "heading":
            level = min(max(int(b.get("level", 2)), min_level), 6)
            self.current_level = level
            return ["#" * level + " " + (b.get("text") or "").strip(), ""]
        if kind == "paragraph":
            text = self.inline(b.get("inlineContent")).strip()
            return [text, ""] if text else []
        if kind == "aside":
            label = b.get("name") or (b.get("style") or "note").capitalize()
            inner = _trim(self.blocks(b.get("content"), min_level))
            if not inner:
                return []
            return [f"> **{label}:** {inner[0]}"] + [("> " + l) if l else ">" for l in inner[1:]] + [""]
        if kind in ("unorderedList", "orderedList"):
            return self._list(b, min_level, kind == "orderedList")
        if kind == "table":
            return self._table(b)
        if kind == "tabNavigator":
            return self._tabs(b)
        if kind == "row":
            lines: list = []
            for column in b.get("columns") or []:
                lines.extend(self.blocks(column.get("content"), min_level))
            return lines
        if kind == "small":
            text = self.inline(b.get("inlineContent")).strip()
            return [f"*{text}*", ""] if text else []
        if kind == "termList":
            lines = []
            for item in b.get("items") or []:
                term = self.inline((item.get("term") or {}).get("inlineContent")).strip()
                definition = _trim(self.blocks((item.get("definition") or {}).get("content"), min_level))
                lines += [f"**{term}**"] + definition + [""]
            return lines
        if kind == "codeListing":
            return ["```" + (b.get("syntax") or "")] + list(b.get("code") or []) + ["```", ""]
        if kind == "links":
            lines = []
            for ident in b.get("items") or []:
                ref = self.refs.get(ident) or {}
                lines.append("- " + self.link(ref.get("title") or ident.rsplit("/", 1)[-1], ref.get("url")))
            return lines + [""] if lines else []
        if kind in ("image", "video"):
            # Keep Apple's caption: some carry guidance ("these indicators might appear the same").
            caption = self.inline((b.get("metadata") or {}).get("abstract")).strip()
            return [f"*{caption}*", ""] if caption else []
        if b.get("inlineContent"):
            text = self.inline(b["inlineContent"]).strip()
            return [text, ""] if text else []
        if b.get("content"):
            return self.blocks(b["content"], min_level)
        return []

    def _list(self, b: dict, min_level: int, ordered: bool) -> list:
        lines: list = []
        start = int(b.get("start", 1)) if ordered else 1
        for index, item in enumerate(b.get("items") or [], start=start):
            marker = f"{index}." if ordered else "-"
            pad = " " * (len(marker) + 1)
            inner = _trim(self.blocks(item.get("content"), min_level))
            if not inner:
                continue
            lines.append(f"{marker} {inner[0]}")
            lines.extend((pad + l) if l else "" for l in inner[1:])
        return lines + [""] if lines else []

    def _cell(self, blocks) -> str:
        parts = []
        for blk in blocks or []:
            if blk.get("type") == "paragraph":
                parts.append(self.inline(blk.get("inlineContent"), in_table=True).strip())
            elif blk.get("type") == "image":
                parts.append(self._image_alt(blk.get("identifier", "")))
            else:
                parts.append(" ".join(l for l in self.blocks([blk]) if l).strip())
        return "<br>".join(p for p in parts if p).replace("\n", " ").replace("|", "\\|")

    def _table(self, b: dict) -> list:
        rows = b.get("rows") or []
        if not rows:
            return []
        cells = [[self._cell(cell) for cell in row] for row in rows]
        width = max(len(row) for row in cells)
        cells = [row + [""] * (width - len(row)) for row in cells]
        spans = b.get("extendedData") or {}

        def origin(r: int, c: int) -> str:
            # Apple marks cells covered by a merged cell with a span of 0; repeat the origin's text.
            while True:
                span = spans.get(f"{r}_{c}") or {}
                if span.get("rowspan") == 0 and r > 0:
                    r -= 1
                elif span.get("colspan") == 0 and c > 0:
                    c -= 1
                else:
                    return cells[r][c]

        resolved = [[origin(r, c) for c in range(width)] for r in range(len(cells))]
        header, body = (resolved[0], resolved[1:]) if b.get("header") == "row" else ([""] * width, resolved)

        def line(row: list) -> str:
            return "| " + " | ".join(row) + " |"

        return [line(header), "| " + " | ".join(["---"] * width) + " |"] + [line(r) for r in body] + [""]

    def _tabs(self, b: dict) -> list:
        parent = self.current_level
        tab_level = min(parent + 1, 6)
        lines: list = []
        for tab in b.get("tabs") or []:
            title = (tab.get("title") or "").strip()
            content = list(tab.get("content") or [])
            if content and content[0].get("type") == "heading" and (content[0].get("text") or "").strip() == title:
                content = content[1:]
            self.current_level = tab_level
            body = _trim(self.blocks(content, min(tab_level + 1, 6)))
            lines += ["#" * tab_level + " " + title, ""] + body + [""]
        self.current_level = parent
        return lines


def render_page(doc: dict, slug: str, section_path: Iterable[str], local_slugs: Iterable[str]) -> str:
    """One HIG page as Markdown, with a small header Claude can grep."""
    meta = doc.get("metadata") or {}
    custom = meta.get("customMetadata") or {}
    renderer = Renderer(doc, local_slugs)
    lines = [f"# {meta.get('title') or slug}", "",
             f"> Source: <{HIG_WEB}/{slug}>",
             f"> Section: {' › '.join(section_path)}",
             f"> Platforms: {pretty_platforms(platforms_of(doc))}"]
    if custom.get("alert-date"):
        note = (custom.get("alert-text") or "").strip()
        lines.append(f"> Apple last changed: {custom['alert-date']}" + (f" ({note})" if note else ""))
    abstract = renderer.inline(doc.get("abstract")).strip()
    lines += ["", abstract, "", "---", ""] if abstract else ["", "---", ""]
    content = next((s.get("content") for s in doc.get("primaryContentSections") or [] if s.get("kind") == "content"), [])
    lines += renderer.blocks(content)
    return finish(lines)


def plain_abstract(doc: dict) -> str:
    renderer = Renderer(doc)
    text = renderer.inline(doc.get("abstract"))
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return re.sub(r"\s+", " ", text.replace("*", "").replace("`", "")).strip()


def render_api_doc(doc: dict) -> str:
    """An Apple API reference page (SwiftUI, UIKit, ...) as compact Markdown."""
    meta = doc.get("metadata") or {}
    renderer = Renderer(doc)
    lines = [f"# {meta.get('title', '')}", ""]
    if meta.get("roleHeading"):
        lines.append(f"> {meta['roleHeading']}")
    platforms = meta.get("platforms") or []
    if platforms:
        def one(p: dict) -> str:
            text = f"{p.get('name', '')} {p.get('introducedAt', '')}".strip()
            if p.get("deprecated"):
                text += " (deprecated)"
            if p.get("beta"):
                text += " (beta)"
            return text
        lines.append("> Availability: " + ", ".join(one(p) for p in platforms))
    lines.append("")
    abstract = renderer.inline(doc.get("abstract")).strip()
    if abstract:
        lines += [abstract, ""]
    for section in doc.get("primaryContentSections") or []:
        kind = section.get("kind")
        if kind == "declarations":
            for decl in section.get("declarations") or []:
                lines += ["```swift", "".join(t.get("text", "") for t in decl.get("tokens") or []), "```", ""]
        elif kind == "parameters":
            lines += ["## Parameters", ""]
            for param in section.get("parameters") or []:
                text = " ".join(l for l in renderer.blocks(param.get("content")) if l).strip()
                lines.append(f"- `{param.get('name', '')}`: {text}")
            lines.append("")
        elif kind == "content":
            lines += renderer.blocks(section.get("content"))
    for topic in doc.get("topicSections") or []:
        lines += ["", f"## Topics: {topic.get('title', '')}", ""]
        for ident in topic.get("identifiers") or []:
            ref = renderer.refs.get(ident) or {}
            path = (ref.get("url") or "").replace("/documentation/", "", 1)
            summary = renderer.inline(ref.get("abstract")).strip()
            lines.append(f"- {ref.get('title', ident)}" + (f" (`{path}`)" if path else "") + (f": {summary}" if summary else ""))
    return finish(lines)
