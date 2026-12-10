import gzip
import http.client
import io
import sys
import unittest
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "swiftui-hig" / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from higkit import asrg, catalog, net, render  # noqa: E402
from fake_apple import asrg_html, para, strong, text  # noqa: E402


class FakeResponse(io.BytesIO):
    def __init__(self, body, encoding=None):
        super().__init__(body)
        self.headers = {"Content-Encoding": encoding} if encoding else {}

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class NetTests(unittest.TestCase):
    def test_refuses_other_hosts(self):
        for url in ("https://example.com/x", "http://developer.apple.com/x", "https://developer.apple.com.evil.com/x"):
            with self.assertRaises(ValueError):
                net.fetch(url)

    def test_retries_then_decodes_gzip(self):
        calls = []

        def opener(request, timeout):
            calls.append(request.full_url)
            if len(calls) < 3:
                raise urllib.error.URLError("dropped")
            return FakeResponse(gzip.compress(b'{"ok": true}'), "gzip")

        body = net.fetch("https://developer.apple.com/a.json", opener=opener, sleep=lambda s: None)
        self.assertEqual(body, b'{"ok": true}')
        self.assertEqual(len(calls), 3)

    def test_retry_asks_for_plain_text_after_a_dropped_gzip_body(self):
        seen = []

        def opener(request, timeout):
            seen.append(request.get_header("Accept-encoding"))
            if len(seen) == 1:
                raise http.client.IncompleteRead(b"", 100)
            return FakeResponse(b'{"ok": true}')

        body = net.fetch("https://developer.apple.com/a.json", opener=opener, sleep=lambda s: None)
        self.assertEqual(body, b'{"ok": true}')
        self.assertEqual(seen, ["gzip", None])

    def test_404_is_not_retried(self):
        def opener(request, timeout):
            raise urllib.error.HTTPError(request.full_url, 404, "nope", {}, None)
        with self.assertRaises(net.FetchError):
            net.fetch("https://developer.apple.com/a.json", opener=opener, sleep=lambda s: None)

    def test_gives_up_after_tries(self):
        def opener(request, timeout):
            raise ConnectionResetError()
        with self.assertRaises(net.FetchError):
            net.fetch("https://developer.apple.com/a.json", tries=3, opener=opener, sleep=lambda s: None)


class RenderTests(unittest.TestCase):
    def doc(self, content, refs=None):
        return {"metadata": {"title": "Buttons", "customMetadata": {"supported-platforms": "ios,macos",
                                                                    "alert-date": "2026-06-08", "alert-text": "New art."}},
                "abstract": [text("A button starts an action.")],
                "primaryContentSections": [{"kind": "content", "content": content}],
                "references": refs or {}}

    def test_header_and_inline(self):
        refs = {"doc://x/tab-bars": {"title": "Tab bars", "url": "/design/human-interface-guidelines/tab-bars"},
                "doc://x/menus": {"title": "Menus", "url": "/design/human-interface-guidelines/menus#Best-practices"},
                "doc://x/api": {"title": "Button", "url": "/documentation/swiftui/button"}}
        content = [{"type": "heading", "level": 2, "text": "Best practices"},
                   para(strong("Use a clear label."), text(" See "), {"type": "reference", "identifier": "doc://x/tab-bars"},
                        text(", "), {"type": "reference", "identifier": "doc://x/menus"}, text(" and "),
                        {"type": "reference", "identifier": "doc://x/api"}, text(" with "),
                        {"type": "codeVoice", "code": "role: .destructive"}, text("."))]
        md = render.render_page(self.doc(content, refs), "buttons", ("Components", "Menus and actions"), {"tab-bars"})
        self.assertIn("> Source: <https://developer.apple.com/design/human-interface-guidelines/buttons>", md)
        self.assertIn("> Section: Components › Menus and actions", md)
        self.assertIn("> Platforms: iOS, macOS", md)
        self.assertIn("> Apple last changed: 2026-06-08 (New art.)", md)
        self.assertIn("A button starts an action.\n\n---", md)
        self.assertIn("**Use a clear label.** See [Tab bars](tab-bars.md), "
                      "[Menus](https://developer.apple.com/design/human-interface-guidelines/menus#Best-practices) and "
                      "[Button](https://developer.apple.com/documentation/swiftui/button) with `role: .destructive`.", md)

    def test_lists_aside_table_tabs(self):
        content = [
            {"type": "unorderedList", "items": [{"content": [para(text("One"))]}, {"content": [para(text("Two"))]}]},
            {"type": "aside", "style": "note", "content": [para(text("Careful here."))]},
            {"type": "table", "header": "row", "rows": [[[para(text("Size"))], [para(text("Use"))]],
                                                        [[para(text("44 pt"))], [para(text("a|b"))]],
                                                        [[para(text("ignored"))], [para(text("Covered"))]]],
             "extendedData": {"2_0": {"rowspan": 0, "colspan": 1}}},
            {"type": "heading", "level": 2, "text": "Platform considerations"},
            {"type": "tabNavigator", "tabs": [{"title": "iOS", "content": [para(text("Phone advice."))]}]},
            {"type": "image", "identifier": "x.png"},
        ]
        md = render.render_page(self.doc(content), "buttons", ("Components",), set())
        self.assertIn("- One\n- Two", md)
        self.assertIn("> **Note:** Careful here.", md)
        self.assertIn("| Size | Use |\n| --- | --- |\n| 44 pt | a\\|b |\n| 44 pt | Covered |", md)
        self.assertIn("## Platform considerations\n\n### iOS\n\nPhone advice.", md)

    def test_heading_anchor_duplicates(self):
        seen = {}
        self.assertEqual(render.heading_anchor("Best practices", seen), "best-practices")
        self.assertEqual(render.heading_anchor("Best practices", seen), "best-practices-1")
        self.assertEqual(render.heading_anchor("iOS, iPadOS", {}), "ios-ipados")


class CatalogTests(unittest.TestCase):
    MD = ("# Buttons\n\n> Source: <x>\n\n---\n\n**Intro rule applies broadly.** text\n\n## Best practices\n\n"
          "**Use a clear label.** More.\n\n- **Keep it short and simple.** More.\n\n**Not a rule**\n\n"
          "## Platform considerations\n\n### iOS\n\n**Use a clear label.** Again.\n")

    def test_headings_ranges_and_paths(self):
        items = catalog.headings("hig/buttons.md", self.MD)
        by_anchor = {h.anchor: h for h in items}
        best = by_anchor["best-practices"]
        self.assertEqual((best.start, best.end), (9, 16))
        self.assertEqual(by_anchor["ios"].path, "Buttons › Platform considerations › iOS")
        self.assertEqual(by_anchor["platform-considerations"].end, 21)

    def test_rules_ids(self):
        rules = catalog.hig_rules("buttons", "hig/buttons.md", self.MD, set())
        self.assertEqual([r.id for r in rules], [
            "hig:buttons#top/intro-rule-applies-broadly",
            "hig:buttons#best-practices/use-a-clear-label",
            "hig:buttons#best-practices/keep-it-short-and-simple",
            "hig:buttons#ios/use-a-clear-label"])
        self.assertEqual(rules[1].line, 11)
        self.assertEqual(rules[1].text, "Use a clear label.")

    def test_duplicate_ids_get_suffix(self):
        md = "## A\n\n**Same rule here.** x\n\n**Same rule here.** y\n"
        rules = catalog.hig_rules("p", "hig/p.md", md, set())
        self.assertEqual([r.id for r in rules], ["hig:p#a/same-rule-here", "hig:p#a/same-rule-here-2"])

    def test_short_rules_and_italics_inside_bold(self):
        md = "## A\n\n**Launch instantly.** Detail.\n\n**Remove articles like *a* and *the* from labels.** More.\n\n**Note.** x\n"
        rules = catalog.hig_rules("p", "hig/p.md", md, set())
        self.assertEqual([r.id for r in rules], ["hig:p#a/launch-instantly", "hig:p#a/remove-articles-like-a-and-the"])

    def test_period_outside_bold_still_counts(self):
        md = "## A\n\n**Avoid more than about ten dots**. Detail.\n\n**Label without period** text\n"
        rules = catalog.hig_rules("p", "hig/p.md", md, set())
        self.assertEqual([(r.id, r.text) for r in rules], [("hig:p#a/avoid-more-than-about-ten-dots", "Avoid more than about ten dots.")])

    def test_link_targets_do_not_change_a_rule(self):
        before = "## A\n\n**Use a clear label.** See [Buttons](https://developer.apple.com/old).\n"
        moved = "## A\n\n**Use a clear label.** See [Buttons](https://developer.apple.com/new).\n"
        reworded = "## A\n\n**Use a clear label.** See [Menus](https://developer.apple.com/old).\n"
        digest = lambda md: catalog.hig_rules("p", "hig/p.md", md, set())[0].digest
        self.assertEqual(digest(before), digest(moved))
        self.assertNotEqual(digest(before), digest(reworded))

    def test_rule_key(self):
        self.assertEqual(catalog.rule_key("Don’t use more than five tabs, ever, please."), "dont-use-more-than-five-tabs")


class AsrgTests(unittest.TestCase):
    def test_sections_and_numbering(self):
        sections = asrg.parse(asrg_html())
        self.assertEqual([s.stem for s in sections],
                         ["0-introduction", "1-safety", "2-performance", "3-business", "4-design", "5-legal", "6-after-you-submit"])
        intro = sections[0].body
        self.assertIn("## Introduction", intro)
        self.assertIn("## Before You Submit", intro)
        self.assertIn("- Test your app for crashes.", intro)
        safety = sections[1].body
        self.assertIn("### 1.1 Objectionable Content\n\nApps should not be offensive.", safety)
        self.assertIn("#### 1.1.1\n\nDefamatory content is not allowed.", safety)
        design = sections[4].body
        self.assertIn("- **(a)** A lettered point.", design)
        self.assertNotIn("Menu", "".join(s.body for s in sections))
        self.assertNotIn("Footer", "".join(s.body for s in sections))

    def test_rules(self):
        sections = asrg.parse(asrg_html())
        md = asrg.render_section(sections[4])
        rules = catalog.asrg_rules("app-review/4-design.md", md, set())
        self.assertEqual([r.id for r in rules], ["asrg:4", "asrg:4.2", "asrg:4.2.1"])
        self.assertEqual(rules[0].text, "Design")  # the parent has no text of its own here
        self.assertEqual(rules[1].text, "Minimum Functionality: Your app should do more than a website.")
        self.assertEqual(rules[2].text, "Apps using ARKit should be rich.")

    def test_format_change_is_detected(self):
        with self.assertRaises(ValueError):
            asrg.parse("<html><h3 id='introduction'>Introduction</h3><p>Only this.</p></html>")


if __name__ == "__main__":
    unittest.main()
