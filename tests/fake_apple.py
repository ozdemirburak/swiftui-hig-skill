"""Made-up Apple data (not Apple's text) in Apple's formats, served from memory for offline tests."""
import json

from higkit import asrg, hig

FILLER = ("This paragraph exists so the page body is long enough to look like a real guideline page "
          "to the safety gates, which reject pages that came back empty or truncated from the server.")


def text(t):
    return {"type": "text", "text": t}


def strong(t):
    return {"type": "strong", "inlineContent": [text(t)]}


def para(*inline):
    return {"type": "paragraph", "inlineContent": list(inline)}


def section_doc(title, entries):
    ids = [f"doc://hig/{slug}" for slug, _, _ in entries]
    refs = {f"doc://hig/{slug}": {"type": "topic", "title": t, "role": role,
                                  "url": f"/design/human-interface-guidelines/{slug}"} for slug, t, role in entries}
    return {"metadata": {"title": title}, "topicSections": [{"identifiers": ids}], "references": refs}


def page_doc(title, platforms, rules, extra=()):
    content = [{"type": "heading", "level": 2, "text": "Best practices", "anchor": "Best-practices"}]
    content += [para(strong(rule), text(" More detail that follows the rule sentence.")) for rule in rules]
    content += [para(text(FILLER))] + list(extra)
    return {"metadata": {"title": title, "customMetadata": {"supported-platforms": platforms,
                                                            "alert-date": "2026-06-08", "alert-text": "Updated."}},
            "abstract": [text(f"{title} keeps things tidy.")],
            "primaryContentSections": [{"kind": "content", "content": content}], "references": {}}


def asrg_html(extra_design_rule=""):
    def section(n, anchor, title, items):
        return f'<h3 data-nr data-sidenav id="{anchor}"><span id="{n}"></span>{n}. {title}</h3><ul class="no-bullet">{items}</ul>'
    design = (f'<li id="minimum-functionality"><span id="4.2"></span><strong>4.2 Minimum Functionality</strong> '
              f'<p>Your app should do more than a website.</p><ul class="no-bullet">'
              f'<li id="4.2.1"><strong>4.2.1</strong> Apps using ARKit should be rich.</li>'
              f'<li><strong>(a)</strong> A lettered point.</li>{extra_design_rule}</ul></li>')
    return ("<html><body><nav>Menu</nav>"
            '<h3 data-sidenav id="introduction">Introduction</h3><p>The guidelines are below.</p>'
            '<h3 data-sidenav id="before-you-submit">Before You Submit</h3><ul><li>Test your app for crashes.</li></ul>'
            + section(1, "safety", "Safety", '<li id="objectionable"><span id="1.1"></span><strong>1.1 Objectionable Content</strong> '
                      '<p>Apps should not be offensive.</p><ul><li id="1.1.1"><strong>1.1.1</strong> Defamatory content is not allowed.</li></ul></li>')
            + section(2, "performance", "Performance", '<li id="2.1"><strong>2.1</strong> App completeness matters.</li>')
            + section(3, "business", "Business", '<li id="3.1"><strong>3.1</strong> Payments use in-app purchase.</li>')
            + section(4, "design", "Design", design)
            + section(5, "legal", "Legal", '<li id="5.1"><strong>5.1</strong> Privacy comes first.</li>')
            + '<h3 data-sidenav id="after-you-submit">After You Submit</h3><p>Timing varies.</p>'
            + "<footer>Footer links</footer></body></html>")


class FakeApple:
    def __init__(self):
        self.pages = {
            "page-a": page_doc("Page A", "ios,ipados,macos", ["Use a tab bar for navigation.", "Keep labels short and clear."]),
            "page-b": page_doc("Page B", "ios", ["Prefer system colors everywhere.", "Support Dark Mode in every view."]),
            "page-c": page_doc("Page C", "tvos", ["Design for the ten-foot experience."]),
        }
        self.html = asrg_html()
        self.errors = {}  # slug -> exception to raise instead of serving the page

    def docs(self):
        out = {s: section_doc(s.title(), [("page-a", "Page A", "article")]) for s in hig.SECTIONS}  # every section lists something
        out["getting-started"] = section_doc("Getting started", [("page-a", "Page A", "article"), ("group-one", "Group One", "collectionGroup")])
        out["group-one"] = section_doc("Group One", [("page-b", "Page B", "article")])
        out["foundations"] = section_doc("Foundations", [("page-c", "Page C", "article")])
        out.update(self.pages)
        return out

    def fetch_bytes(self, url):
        if url == asrg.ASRG_URL:
            return self.html.encode()
        slug = url.rsplit("/", 1)[-1].removesuffix(".json")
        if slug in self.errors:
            raise self.errors[slug]
        return json.dumps(self.docs()[slug]).encode()

    def fetch_json(self, url):
        return json.loads(self.fetch_bytes(url))
