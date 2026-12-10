"""Convert Apple's App Store Review Guidelines page (HTML) into one Markdown file per section.

Numbered guidelines (4.1, 4.2.1, ...) become headings so each one has a stable ID, `asrg:<number>`.
"""
from __future__ import annotations

import re
from html.parser import HTMLParser
from typing import NamedTuple

ASRG_URL = "https://developer.apple.com/app-store/review/guidelines/"
_NUM = re.compile(r"^\d+(?:\.\d+)*$")
_VOID = {"br", "img", "hr", "input", "meta", "link", "source", "wbr", "area", "base", "col", "embed", "param", "track"}
_SKIP = {"script", "style", "nav", "footer", "form", "button", "svg", "noscript"}


class Section(NamedTuple):
    stem: str
    title: str
    anchor: str
    body: str


class _Node:
    __slots__ = ("tag", "attrs", "children")

    def __init__(self, tag: str, attrs) -> None:
        self.tag = tag
        self.attrs = dict(attrs)
        self.children: list = []


class _Builder(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = _Node("root", [])
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = _Node(tag, attrs)
        self.stack[-1].children.append(node)
        if tag not in _VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].children.append(_Node(tag, attrs))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("\xa0", " ")).strip()


def _slug(text: str) -> str:
    return "-".join(re.findall(r"[a-z0-9]+", text.lower())) or "section"


def _number_of(node: _Node):
    ident = node.attrs.get("id") or ""
    if _NUM.match(ident):
        return ident
    for child in node.children:
        if isinstance(child, _Node) and child.tag == "span" and _NUM.match(child.attrs.get("id") or ""):
            return child.attrs["id"]
        if isinstance(child, str) and child.strip():
            return None
    return None


def _wrap(mark: str, text: str) -> str:
    """Bold/italic markers hug the words; surrounding spaces stay outside (so "**(i) Title:** All")."""
    stripped = text.strip()
    if not stripped:
        return text if text.isspace() else ""
    lead = " " if text[:1].isspace() else ""
    trail = " " if text[-1:].isspace() else ""
    return f"{lead}{mark}{stripped}{mark}{trail}"


def _inline(node) -> str:
    if isinstance(node, str):
        return node
    if node.tag in _SKIP or node.tag in ("img", "sup"):
        return ""
    if node.tag == "br":
        return " "
    inner = "".join(_inline(child) for child in node.children)
    if node.tag in ("strong", "b"):
        return _wrap("**", inner)
    if node.tag in ("em", "i"):
        return _wrap("*", inner)
    if node.tag == "code":
        return f"`{inner.strip()}`"
    if node.tag == "a":
        href = node.attrs.get("href") or ""
        text = _clean(inner)
        if not text:
            return ""
        if href.startswith("/"):
            href = "https://developer.apple.com" + href
        return f"[{text}]({href})" if href.startswith("http") else inner
    return inner


class _Writer:
    def __init__(self) -> None:
        self.sections: list = []  # [stem, title, anchor, lines]
        self.numeric = 0
        self.buffer: list = []

    def _lines(self) -> list:
        if not self.sections:
            self.sections.append(["0-introduction", "Introduction", "introduction", []])
        return self.sections[-1][3]

    def flush(self) -> None:
        text = _clean("".join(self.buffer))
        self.buffer = []
        if text:
            self._lines().extend([text, ""])

    def paragraph(self, text: str) -> None:
        self.flush()
        if text:
            self._lines().extend([text, ""])

    def heading(self, level: int, text: str) -> None:
        self.flush()
        self._lines().extend(["#" * level + " " + text, ""])

    def bullet(self, indent: int, text: str) -> None:
        self.flush()
        if text:
            self._lines().append("  " * indent + "- " + text)

    def end_list(self) -> None:
        lines = self._lines()
        if lines and lines[-1] != "":
            lines.append("")

    def start_section(self, number, title: str, anchor: str) -> None:
        self.flush()
        if number:
            self.numeric += 1
            stem = f"{number}-{_slug(re.sub(r'^[0-9.]+', '', title))}"
            self.sections.append([stem, title, anchor, []])
        elif self.numeric == 0:
            if not self.sections:
                self.sections.append(["0-introduction", "Introduction", anchor or "introduction", []])
        else:
            self.sections.append([f"{self.numeric + 1}-{_slug(title)}", title, anchor, []])
        self.heading(2, title)


def _walk(node: _Node, w: _Writer) -> None:
    for child in node.children:
        if isinstance(child, str):
            if child.strip():
                w.buffer.append(child)
            continue
        tag = child.tag
        if tag in _SKIP:
            continue
        if tag in ("h1", "h2", "h3"):
            w.start_section(_number_of(child), _clean(_inline(child)), child.attrs.get("id") or "")
        elif tag in ("h4", "h5", "h6"):
            w.heading(3, _clean(_inline(child)))
        elif tag == "p":
            w.paragraph(_clean(_inline(child)))
        elif tag in ("ul", "ol"):
            w.flush()
            _list(child, w, 0)
            w.end_list()
        elif tag in ("strong", "b", "em", "i", "a", "span", "code", "br"):
            w.buffer.append(_inline(child))
        else:
            _walk(child, w)
    w.flush()


def _list(ul: _Node, w: _Writer, indent: int) -> None:
    for li in (c for c in ul.children if isinstance(c, _Node) and c.tag == "li"):
        number = _number_of(li)
        if number:
            _guideline(li, number, w)
        else:
            _bullet(li, w, indent)


def _guideline(li: _Node, number: str, w: _Writer) -> None:
    children = list(li.children)
    title = ""
    for i, child in enumerate(children):
        if isinstance(child, _Node) and child.tag in ("strong", "b"):
            title = _clean(_inline(child)).strip("*")
            title = title[len(number):].strip(" .") if title.startswith(number) else title
            children = children[i + 1:]
            break
    w.heading(min(2 + number.count("."), 6), f"{number} {title}".strip())
    holder = _Node("div", [])
    holder.children = [c for c in children if not (isinstance(c, _Node) and c.tag == "span" and _NUM.match(c.attrs.get("id") or ""))]
    _walk(holder, w)


def _bullet(li: _Node, w: _Writer, indent: int) -> None:
    inline_parts, nested = [], []
    for child in li.children:
        if isinstance(child, _Node) and child.tag in ("ul", "ol"):
            nested.append(child)
        elif isinstance(child, _Node) and child.tag == "p":
            inline_parts.append(" " + _inline(child) + " ")
        else:
            inline_parts.append(_inline(child))
    w.bullet(indent, _clean("".join(inline_parts)))
    for sub in nested:
        _list(sub, w, indent + 1)


def parse(html: str) -> list:
    """Sections of the guidelines, in Apple's order."""
    start_id = html.find('id="introduction"')
    if start_id < 0:
        raise ValueError("App Store Review Guidelines: introduction heading not found; page format may have changed")
    start = html.rfind("<h3", 0, start_id)
    end = html.find("<footer", start)
    if end < 0:
        raise ValueError("App Store Review Guidelines: page footer not found; the download was truncated or the format changed")
    builder = _Builder()
    builder.feed(html[start:end])
    writer = _Writer()
    _walk(builder.root, writer)
    sections = [Section(stem, title, anchor, "\n".join(lines).strip() + "\n") for stem, title, anchor, lines in writer.sections]
    if sum(1 for s in sections if s.stem[:1].isdigit() and not s.stem.startswith("0-")) < 5:
        raise ValueError("App Store Review Guidelines: fewer than 5 numbered sections found; page format may have changed")
    return sections


def render_section(section: Section) -> str:
    return (f"# App Store Review Guidelines: {section.title}\n\n"
            f"> Source: <{ASRG_URL}#{section.anchor}>\n"
            f"> Section: App Store Review Guidelines\n\n"
            f"{section.body}")
