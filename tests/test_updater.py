import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "swiftui-hig" / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from higkit import checker, gates, updater  # noqa: E402
from higkit.scan import scan  # noqa: E402
from fake_apple import FakeApple, page_doc  # noqa: E402

LIMITS = gates.Limits(min_pages=2, min_rules=3, min_asrg_files=5, min_asrg_bytes=50)
CHECK = """# Sample checks

### TAB-01 · Navigation uses a tab bar

- **Severity:** High
- **Platforms:** iOS
- **Enforces:** `hig:page-a#best-practices/use-a-tab-bar-for-navigation`
- **Apple asks:** top-level navigation goes in a tab bar.
- **Find in code:** `struct \\w*TabBar\\w*: View`
- **Find in app:** a hand-made bar at the bottom.
- **Fix (SwiftUI):** use `TabView`.
"""


class UpdaterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.skill = Path(self.tmp.name) / "skill"
        (self.skill / "checks").mkdir(parents=True)
        (self.skill / "checks" / "sample.md").write_text(CHECK)
        (self.skill / "CHANGELOG.md").write_text("# Changelog\n")
        (self.skill / "pending.md").write_text("# Pending repairs\n")
        self.apple = FakeApple()
        self.logs = []

    def tearDown(self):
        self.tmp.cleanup()

    def run_update(self, today):
        return updater.run_update(self.skill, self.apple.fetch_json, self.apple.fetch_bytes,
                                  today=today, limits=LIMITS, log=self.logs.append)

    def written(self):
        """Every file the refresh writes, with its bytes."""
        files = [self.skill / "CHANGELOG.md", self.skill / "pending.md", *(self.skill / "apple").rglob("*")]
        return {p.relative_to(self.skill).as_posix(): p.read_bytes() for p in files if p.is_file()}

    def test_first_run_builds_layer(self):
        self.assertEqual(self.run_update("2026-11-16"), 0)
        apple = self.skill / "apple"
        self.assertTrue((apple / "hig" / "page-a.md").exists())
        self.assertEqual(sorted(p.name for p in (apple / "app-review").glob("*.md"))[1], "1-safety.md")
        meta = json.loads((apple / "meta.json").read_text())
        self.assertEqual((meta["hig_pages"], meta["in_scope_pages"]), (3, 2))
        rules = (apple / "rules.tsv").read_text()
        self.assertIn("hig:page-a#best-practices/use-a-tab-bar-for-navigation\thig/page-a.md", rules)
        self.assertIn("asrg:4.2.1", rules)
        index = (apple / "index.md").read_text()
        self.assertIn("## Getting started › Group One", index)
        self.assertIn("## Out of scope (tvOS or visionOS only)", index)
        self.assertIn("## 2026-11-16: Apple refresh", (self.skill / "CHANGELOG.md").read_text())
        self.assertTrue((self.skill / ".last-refresh").exists())
        self.assertIn("First download: 3 HIG pages", self.logs[-1])
        self.assertEqual((self.skill / "pending.md").read_text(), "# Pending repairs\n")
        self.assertEqual(checker.run(self.skill, limits=LIMITS), 0)

    def test_second_run_changes_nothing(self):
        self.run_update("2026-11-16")
        before = self.written()
        self.assertEqual(self.run_update("2026-11-23"), 0)
        self.assertEqual(self.written(), before)
        self.assertIn("No changes on Apple's side.", self.logs)

    def test_changed_rule_suspends_citing_check(self):
        self.run_update("2026-11-16")
        self.apple.pages["page-a"] = page_doc("Page A", "ios,ipados,macos",
                                              ["Use a tab bar for top-level navigation.", "Keep labels short and clear.", "Brand new rule appears here."])
        self.assertEqual(self.run_update("2026-11-23"), 0)
        pending = (self.skill / "pending.md").read_text()
        self.assertIn("- TAB-01: `hig:page-a#best-practices/use-a-tab-bar-for-navigation` (removed)", pending)
        self.assertIn("`hig:page-a#best-practices/brand-new-rule-appears-here`", pending)
        self.assertTrue((self.skill / "apple" / "rules.previous.tsv").exists())
        self.assertIn("Checks suspended until repaired: TAB-01", (self.skill / "CHANGELOG.md").read_text())
        self.assertIn("1 check(s) need repair", self.logs[-1])
        # A suspended citation is reported, not a failure.
        self.assertEqual(checker.run(self.skill, limits=LIMITS), 0)

    def test_broken_refresh_keeps_current_copy(self):
        self.run_update("2026-11-16")
        before = (self.skill / "apple" / "rules.tsv").read_text()
        del self.apple.pages["page-b"]
        self.apple.html = "<html>nothing here</html>"
        self.assertEqual(self.run_update("2026-11-23"), 1)
        self.assertEqual((self.skill / "apple" / "rules.tsv").read_text(), before)
        self.assertIn("Refresh failed, current copy kept", (self.skill / "CHANGELOG.md").read_text())
        self.assertTrue(self.logs[-1].startswith("Refresh failed:"))
        self.assertFalse((self.skill / ".staging").exists())
        self.assertFalse((self.skill / ".update.lock").exists())

    def test_page_drop_over_ten_percent_fails(self):
        self.run_update("2026-11-16")
        self.apple.pages["page-b"] = page_doc("Page B", "ios", [])  # fewer rules is fine, but...
        problems = gates.check_apple_layer(self.skill / "apple", {"hig_pages": 30, "rules": 6}, LIMITS)
        self.assertTrue(any("hig_pages dropped" in p for p in problems))

    def test_user_edits_are_left_alone(self):
        self.run_update("2026-11-16")
        lessons = "# Lessons\n\n- 2026-11-20: prefer .borderedProminent once per screen.\n"
        (self.skill / "lessons.md").write_text(lessons)
        self.apple.pages["page-b"] = page_doc("Page B", "ios", ["Prefer system colors everywhere.", "Support Dark Mode in every view.", "Another one."])
        self.assertEqual(self.run_update("2026-11-23"), 0)
        self.assertIn("## 2026-11-23: Apple refresh", (self.skill / "CHANGELOG.md").read_text())
        self.assertEqual((self.skill / "lessons.md").read_text(), lessons)
        self.assertEqual((self.skill / "checks" / "sample.md").read_text(), CHECK)

    def test_lock_blocks_second_runner(self):
        (self.skill / ".update.lock").write_text(str(os.getpid()))  # a live process holds it
        self.assertEqual(self.run_update("2026-11-16"), 2)


class CheckerAndScanTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.skill = Path(self.tmp.name) / "skill"
        (self.skill / "checks").mkdir(parents=True)
        (self.skill / "checks" / "sample.md").write_text(CHECK)
        apple = FakeApple()
        updater.run_update(self.skill, apple.fetch_json, apple.fetch_bytes, today="2026-11-16", limits=LIMITS,
                           log=lambda *_: None)

    def tearDown(self):
        self.tmp.cleanup()

    def test_bad_checks_are_reported(self):
        (self.skill / "checks" / "bad.md").write_text(
            "### BAD-01 · Broken\n\n- **Severity:** Huge\n- **Platforms:** iOS\n"
            "- **Enforces:** `hig:page-a#best-practices/no-such-rule`\n- **Apple asks:** x\n- **Find in code:** `(unclosed`\n")
        rules = {r.id for r in checker.catalog.read_rules(self.skill / "apple" / "rules.tsv")}
        problems, _ = checker.validate(self.skill, checker.parse_checks(self.skill), rules)
        text = "\n".join(problems)
        self.assertIn("severity must be one of", text)
        self.assertIn("unknown rule hig:page-a#best-practices/no-such-rule", text)
        self.assertIn("bad regex", text)
        self.assertIn("needs at least one 'Fix (...)'", text)

    def test_coverage_counts_in_scope_rules_only(self):
        rules = checker.catalog.read_rules(self.skill / "apple" / "rules.tsv")
        stats = checker.coverage(self.skill, rules, checker.parse_checks(self.skill))
        hig_scoped = 4  # page-a (2) + page-b (2); page-c is tvOS-only
        self.assertEqual(stats["in_scope"], hig_scoped + sum(1 for r in rules if r.id.startswith("asrg:")))
        self.assertEqual(stats["enforced"], 1)

    def test_multiline_pattern_reported_once_at_its_start(self):
        (self.skill / "checks" / "multi.md").write_text(CHECK.replace("TAB-01", "ICONBTN-01").replace(
            "`struct \\w*TabBar\\w*: View`", "`(?s)Button\\s*\\{[^}]*\\}\\s*label:\\s*\\{\\s*Image\\(systemName:`"))
        project = Path(self.tmp.name) / "App2"
        project.mkdir()
        (project / "V.swift").write_text("VStack {\n    Button {\n        delete()\n    } label: {\n        Image(systemName: \"trash\")\n    }\n}\n")
        report = scan(project, self.skill, only={"ICONBTN-01"})
        self.assertIn("ICONBTN-01 [High] Navigation uses a tab bar: 1 match(es)", report)
        self.assertIn("V.swift:2: Button {", report)

    def test_platform_filter_and_pbxproj_infoplist_keys(self):
        (self.skill / "checks" / "plist.md").write_text(
            "### FULL-01 · No full-screen lock\n\n- **Severity:** High\n- **Platforms:** iPadOS\n"
            "- **Enforces:** `hig:page-a#best-practices/use-a-tab-bar-for-navigation`\n- **Apple asks:** x\n"
            "- **Find in plist:** `<key>UIRequiresFullScreen</key>`\n- **Fix (SwiftUI):** remove it.\n")
        ios = Path(self.tmp.name) / "IOSApp" / "App.xcodeproj"
        ios.mkdir(parents=True)
        (ios / "project.pbxproj").write_text('SDKROOT = iphoneos;\n\t\t\t\tINFOPLIST_KEY_UIRequiresFullScreen = YES;\n')
        report = scan(ios.parent, self.skill, only={"FULL-01"})
        self.assertIn("platforms iOS, iPadOS (project.pbxproj)", report)
        self.assertIn("App.xcodeproj/project.pbxproj:2: <key>UIRequiresFullScreen</key> YES", report)
        mac = Path(self.tmp.name) / "MacApp" / "App.xcodeproj"
        mac.mkdir(parents=True)
        (mac / "project.pbxproj").write_text('SDKROOT = macosx;\nINFOPLIST_KEY_UIRequiresFullScreen = YES;\n')
        self.assertIn("with 0 checks", scan(mac.parent, self.skill, only={"FULL-01"}))
        self.assertIn("1 match(es)", scan(mac.parent, self.skill, only={"FULL-01"}, platforms=set()))

    def test_scan_ignores_comments_previews_and_test_targets(self):
        project = Path(self.tmp.name) / "App3"
        (project / "AppTests").mkdir(parents=True)
        (project / "V.swift").write_text(
            "let url = \"https://x\" // struct TrailingTabBar: View\n"
            "/* struct BlockTabBar: View\n   struct StillComment: View */\n"
            "#Preview {\n    struct PreviewTabBar: View { var body: some View { EmptyView() } }\n}\n"
            "struct RealTabBar: View {\n}\n")
        (project / "AppTests" / "T.swift").write_text("struct TestTabBar: View {}\n")
        report = scan(project, self.skill, only={"TAB-01"})
        self.assertIn("V.swift:7: struct RealTabBar: View {", report)
        for word in ("TrailingTabBar", "BlockTabBar", "PreviewTabBar", "TestTabBar"):
            self.assertNotIn(word, report)

    def test_scan_finds_pattern_and_skips_comments(self):
        project = Path(self.tmp.name) / "App"
        (project / "Views").mkdir(parents=True)
        (project / "Views" / "Bar.swift").write_text("// struct OldTabBar: View\nstruct MyTabBar: View {\n}\n")
        (project / "Pods" / "X").mkdir(parents=True)
        (project / "Pods" / "X" / "Y.swift").write_text("struct PodTabBar: View {}\n")
        report = scan(project, self.skill)
        self.assertIn("TAB-01 [High] Navigation uses a tab bar: 1 match(es)", report)
        self.assertIn("Views/Bar.swift:2: struct MyTabBar: View {", report)
        self.assertNotIn("Pods", report)

    def test_scan_single_file_errors_and_case_insensitive_platforms(self):
        single = Path(self.tmp.name) / "Single.swift"
        single.write_text("struct MyTabBar: View {}\n")
        report = scan(single, self.skill, platforms={"ios"})
        self.assertIn("platforms iOS (given)", report)
        self.assertIn("Single.swift:1: struct MyTabBar: View {}", report)
        empty = Path(self.tmp.name) / "EmptyDir"
        empty.mkdir()
        self.assertIn("no .swift, .plist, .pbxproj or .xcprivacy files", scan(empty, self.skill))
        with self.assertRaises(FileNotFoundError):
            scan(Path(self.tmp.name) / "DoesNotExist", self.skill)
        with self.assertRaises(ValueError):
            scan(single, self.skill, platforms={"android"})
        with self.assertRaises(ValueError):
            scan(single, self.skill, only={"NOPE-99"})

    def test_show_cli_filters_and_errors(self):
        import subprocess
        show = Path(__file__).resolve().parents[1] / "skills" / "swiftui-hig" / "scripts" / "show.py"
        ok = subprocess.run([sys.executable, str(show), "--list", "--platform", "macos", "--severity", "critical",
                             "--search", "voiceover"], capture_output=True, text=True)
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertIn("A11Y-", ok.stdout)
        bad_file = subprocess.run([sys.executable, str(show), "--list", "--file", "nonexistent"],
                                  capture_output=True, text=True)
        self.assertNotEqual(bad_file.returncode, 0)
        self.assertIn("available:", bad_file.stderr)
        bad_plat = subprocess.run([sys.executable, str(show), "--list", "--platform", "android"],
                                  capture_output=True, text=True)
        self.assertNotEqual(bad_plat.returncode, 0)

    def test_scan_json_sarif_fail_on_and_xcprivacy(self):
        import json, subprocess
        scan_cli = Path(__file__).resolve().parents[1] / "skills" / "swiftui-hig" / "scripts" / "scan.py"
        proj = Path(self.tmp.name) / "CIApp"
        proj.mkdir()
        (proj / "App.swift").write_text("let up = ProcessInfo.processInfo.systemUptime\n")
        (proj / "PrivacyInfo.xcprivacy").write_text("<plist><dict><key>NSPrivacyTracking</key><false/></dict></plist>\n")

        # JSON output catches both Swift and .xcprivacy with REVIEW-15
        j = subprocess.run([sys.executable, str(scan_cli), str(proj), "--check", "REVIEW-15", "--format", "json"],
                           capture_output=True, text=True)
        self.assertEqual(j.returncode, 0, j.stderr)
        payload = json.loads(j.stdout)
        self.assertEqual(payload["files_scanned"], 2)
        self.assertEqual(payload["match_count"], 2)
        self.assertEqual({f["file"] for f in payload["findings"]}, {"App.swift", "PrivacyInfo.xcprivacy"})

        # SARIF 2.1.0 output is valid and maps Critical -> error
        s = subprocess.run([sys.executable, str(scan_cli), str(proj), "--check", "REVIEW-15", "--format", "sarif"],
                           capture_output=True, text=True)
        self.assertEqual(s.returncode, 0, s.stderr)
        sarif = json.loads(s.stdout)
        self.assertEqual(sarif["version"], "2.1.0")
        self.assertEqual(sarif["runs"][0]["tool"]["driver"]["name"], "swiftui-hig")
        self.assertEqual(len(sarif["runs"][0]["results"]), 2)
        self.assertEqual(sarif["runs"][0]["results"][0]["level"], "error")

        # --fail-on exits 1 when severity meets threshold, 0 when below or no matches
        f_hit = subprocess.run([sys.executable, str(scan_cli), str(proj), "--check", "REVIEW-15", "--fail-on", "critical"],
                               capture_output=True, text=True)
        self.assertEqual(f_hit.returncode, 1)
        clean = Path(self.tmp.name) / "CleanApp"
        clean.mkdir()
        (clean / "Ok.swift").write_text("struct Ok: View { var body: some View { Text(\"Hi\") } }\n")
        f_ok = subprocess.run([sys.executable, str(scan_cli), str(clean), "--check", "REVIEW-15", "--fail-on", "low"],
                              capture_output=True, text=True)
        self.assertEqual(f_ok.returncode, 0, f_ok.stderr)


if __name__ == "__main__":
    unittest.main()
