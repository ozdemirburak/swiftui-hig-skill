"""Failure modes of the refresh: the current copy must always survive."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "swiftui-hig" / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from higkit import checker, fsutil, gates, net, updater  # noqa: E402
from fake_apple import FakeApple, page_doc, para, strong, text  # noqa: E402

LIMITS = gates.Limits(min_pages=2, min_rules=3, min_asrg_files=5, min_asrg_bytes=50)
CHECK = """# Sample

### TAB-01 · Navigation uses a tab bar

- **Severity:** High
- **Platforms:** iOS
- **Enforces:** `hig:page-a#best-practices/use-a-tab-bar-for-navigation`
- **Apple asks:** x
- **Find in app:** y
- **Fix (SwiftUI):** z

### SEC-01 · Whole-section citation

- **Severity:** Low
- **Platforms:** iOS
- **Enforces:** `hig:page-b#best-practices`
- **Apple asks:** x
- **Find in app:** y
- **Fix (SwiftUI):** z
"""


def snapshot(root: Path) -> dict:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.skill = Path(self.tmp.name) / "skill"
        (self.skill / "checks").mkdir(parents=True)
        (self.skill / "checks" / "sample.md").write_text(CHECK)
        (self.skill / "CHANGELOG.md").write_text("# Changelog\n")
        (self.skill / "pending.md").write_text("# Pending repairs\n")
        self.apple = FakeApple()

    def tearDown(self):
        self.tmp.cleanup()

    def run_update(self, today="2026-11-16", limits=LIMITS):
        return updater.run_update(self.skill, self.apple.fetch_json, self.apple.fetch_bytes,
                                  today=today, limits=limits, log=lambda *_: None)


class SwapTests(Base):
    def test_recovers_from_a_crash_between_swap_steps(self):
        self.run_update()
        before = snapshot(self.skill / "apple")
        old = self.skill / ".apple-old"
        old.mkdir()
        for name in ("rules.tsv", "index.md"):  # crash after moving these two aside
            (self.skill / "apple" / name).rename(old / name)
        self.assertEqual(self.run_update("2026-11-23"), 0)
        self.assertEqual(snapshot(self.skill / "apple"), before)
        self.assertFalse(old.exists())
        self.assertIn("recovered the previous copy", (self.skill / "CHANGELOG.md").read_text())

    def test_failed_rename_rolls_back_to_the_old_copy(self):
        self.run_update()
        before = snapshot(self.skill / "apple")
        self.apple.pages["page-b"] = page_doc("Page B", "ios", ["Prefer system colors everywhere.", "A changed rule appears."])
        real_rename, calls = Path.rename, []

        def flaky(path, target):
            calls.append(path)
            if ".staging" in str(path) and len([c for c in calls if ".staging" in str(c)]) == 3:
                raise OSError("simulated failure")
            return real_rename(path, target)

        with mock.patch.object(Path, "rename", flaky):
            self.assertEqual(self.run_update("2026-11-23"), 1)
        self.assertEqual(snapshot(self.skill / "apple"), before)
        self.assertIn("Refresh failed while swapping", (self.skill / "CHANGELOG.md").read_text())

    def test_dot_files_in_apple_are_not_changes(self):
        self.run_update()
        (self.skill / "apple" / ".DS_Store").write_bytes(b"\0finder")
        apple, changelog = snapshot(self.skill / "apple"), (self.skill / "CHANGELOG.md").read_bytes()
        self.assertEqual(self.run_update("2026-11-23"), 0)
        self.assertEqual(snapshot(self.skill / "apple"), apple)  # .DS_Store included
        self.assertEqual((self.skill / "CHANGELOG.md").read_bytes(), changelog)


class GateTests(Base):
    def test_mass_rule_disappearance_is_blocked_unless_accepted(self):
        self.run_update()
        before = snapshot(self.skill / "apple")
        for slug in ("page-a", "page-b"):
            doc = self.apple.pages[slug]
            doc["primaryContentSections"][0]["content"][0]["text"] = "Guidance"  # every rule ID changes anchor
        strict = LIMITS._replace(churn_floor=1, max_churn=0.2)
        self.assertEqual(self.run_update("2026-11-23", strict), 1)
        self.assertEqual(snapshot(self.skill / "apple"), before)
        self.assertIn("rule IDs would disappear", (self.skill / "CHANGELOG.md").read_text())
        self.assertEqual(self.run_update("2026-11-23", strict._replace(max_churn=1.0, max_drop=1.0)), 0)

    def test_truncated_review_guidelines_page_fails(self):
        self.run_update()
        self.apple.html = self.apple.html.split("<footer")[0][:-200]
        self.assertEqual(self.run_update("2026-11-23"), 1)
        self.assertIn("footer not found", (self.skill / "CHANGELOG.md").read_text())

    def test_page_that_keeps_dropping_gets_a_second_round(self):
        calls = {"n": 0}
        real = self.apple.fetch_bytes

        def flaky(url):
            if url.endswith("/page-b.json"):
                calls["n"] += 1
                if calls["n"] == 1:
                    raise net.FetchError("dropped")
            return real(url)

        self.apple.fetch_bytes = flaky
        self.assertEqual(self.run_update(), 0)
        self.assertEqual(calls["n"], 2)
        self.assertTrue((self.skill / "apple" / "hig" / "page-b.md").exists())

    def test_one_missing_page_is_tolerated(self):
        self.run_update()
        self.apple.errors["page-b"] = net.FetchError("HTTP 404", status=404)
        self.assertEqual(self.run_update("2026-11-23", LIMITS._replace(max_drop=0.5)), 0)
        self.assertFalse((self.skill / "apple" / "hig" / "page-b.md").exists())
        self.assertIn("missing_pages", (self.skill / "apple" / "meta.json").read_text())


class ChangeTrackingTests(Base):
    def test_body_text_change_suspends_the_citing_check(self):
        self.run_update()
        doc = self.apple.pages["page-a"]
        doc["primaryContentSections"][0]["content"][1] = para(strong("Use a tab bar for navigation."), text(" Now at least 48 pt."))
        self.assertEqual(self.run_update("2026-11-23"), 0)
        self.assertIn("- TAB-01: `hig:page-a#best-practices/use-a-tab-bar-for-navigation` (changed)",
                      (self.skill / "pending.md").read_text())

    def test_section_citations_are_validated_and_tracked(self):
        self.run_update()
        self.assertEqual(checker.run(self.skill, limits=LIMITS), 0)  # hig:page-b#best-practices is a real section
        self.apple.pages["page-b"]["primaryContentSections"][0]["content"].append(para(text("A new sentence in the section.")))
        self.run_update("2026-11-23")
        self.assertIn("- SEC-01: `hig:page-b#best-practices` (changed)", (self.skill / "pending.md").read_text())


class SmallPieces(unittest.TestCase):
    def test_write_atomic_keeps_old_file_when_the_disk_is_full(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "CHANGELOG.md"
            path.write_text("old content\n")
            with mock.patch.object(os, "fsync", side_effect=OSError(28, "No space left on device")):
                with self.assertRaises(OSError):
                    fsutil.write_atomic(path, "new content\n")
            self.assertEqual(path.read_text(), "old content\n")
            self.assertEqual(sorted(p.name for p in Path(tmp).iterdir()), ["CHANGELOG.md"])

    def test_host_check_rejects_credentials_and_ports(self):
        for url in ("https://evil.com\\@developer.apple.com/x", "https://user@developer.apple.com/x",
                    "https://developer.apple.com:8443/x"):
            with self.assertRaises(ValueError):
                net.check_host(url)
        net.check_host("https://developer.apple.com:443/x")

    def test_stale_lock_from_a_dead_process_is_broken(self):
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp) / ".update.lock"
            lock.write_text("999999")
            self.assertTrue(updater._acquire_lock(lock))


if __name__ == "__main__":
    unittest.main()
