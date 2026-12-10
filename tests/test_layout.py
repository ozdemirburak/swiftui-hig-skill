"""The skill folder (code, checks) and the data folder (Apple's copy, lessons, pending, log) are separate,
so plugin updates, which replace the skill folder, never touch the user's data."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "swiftui-hig"
sys.path.insert(0, str(SKILL / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from higkit import checker, gates, paths, updater  # noqa: E402
from fake_apple import FakeApple  # noqa: E402

LIMITS = gates.Limits(min_pages=2, min_rules=3, min_asrg_files=5, min_asrg_bytes=50)
CHECK = """### TAB-01 · Navigation uses a tab bar

- **Severity:** High
- **Platforms:** iOS
- **Enforces:** `hig:page-a#best-practices/use-a-tab-bar-for-navigation`
- **Apple asks:** x
- **Find in app:** y
- **Fix (SwiftUI):** z
"""


class DataFolderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.skill, self.data = base / "plugin-root", base / "plugin-data"
        (self.skill / "checks").mkdir(parents=True)
        (self.skill / "checks" / "tabs.md").write_text(CHECK)
        self.apple = FakeApple()

    def tearDown(self):
        self.tmp.cleanup()

    def test_refresh_writes_only_to_the_data_folder(self):
        paths.ensure_data(self.data)
        code = updater.run_update(self.skill, self.apple.fetch_json, self.apple.fetch_bytes, today="2026-11-16",
                                  limits=LIMITS, log=lambda *_: None, data=self.data)
        self.assertEqual(code, 0)
        self.assertTrue((self.data / "apple" / "rules.tsv").exists())
        self.assertIn("Apple refresh", (self.data / "CHANGELOG.md").read_text())
        self.assertEqual(sorted(p.name for p in self.skill.iterdir()), ["checks"])  # nothing written beside the code
        self.assertEqual(checker.run(self.skill, limits=LIMITS, data=self.data), 0)

    def test_suspended_check_is_recorded_in_the_data_folder(self):
        paths.ensure_data(self.data)
        run = lambda day: updater.run_update(self.skill, self.apple.fetch_json, self.apple.fetch_bytes, today=day,
                                             limits=LIMITS, log=lambda *_: None, data=self.data)
        run("2026-11-16")
        doc = self.apple.pages["page-a"]
        doc["primaryContentSections"][0]["content"][1]["inlineContent"][1]["text"] = " Changed detail."
        run("2026-11-23")
        self.assertIn("TAB-01", (self.data / "pending.md").read_text())


class DataDirResolution(unittest.TestCase):
    def test_defaults_to_the_skill_folder(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("SWIFTUI_HIG_DATA", None)
            self.assertEqual(paths.data_dir(None), paths.SKILL)
            self.assertEqual(paths.data_dir(""), paths.SKILL)                       # "${CLAUDE_PLUGIN_DATA}" unset in Bash
            self.assertEqual(paths.data_dir("${CLAUDE_PLUGIN_DATA}"), paths.SKILL)  # not substituted outside a plugin

    def test_explicit_folder_and_environment(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(paths.data_dir(tmp), Path(tmp).resolve())
            with mock.patch.dict(os.environ, {"SWIFTUI_HIG_DATA": tmp}):
                self.assertEqual(paths.data_dir(None), Path(tmp).resolve())

    def test_starter_files_are_created_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "d"
            paths.ensure_data(data)
            (data / "lessons.md").write_text("# Lessons\n\n- mine\n")
            paths.ensure_data(data)
            self.assertIn("- mine", (data / "lessons.md").read_text())
            self.assertEqual(sorted(p.name for p in data.iterdir()), ["CHANGELOG.md", "lessons.md", "pending.md"])


class RepoLayout(unittest.TestCase):
    def test_plugin_and_marketplace_manifests_agree(self):
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
        entry = market["plugins"][0]
        self.assertEqual(entry["name"], plugin["name"])
        self.assertEqual(entry["source"], "./")
        self.assertTrue((ROOT / "skills" / plugin["name"] / "SKILL.md").exists())

    def test_skill_name_matches_its_folder(self):
        head = (SKILL / "SKILL.md").read_text().split("\n")[1]
        self.assertEqual(head, f"name: {SKILL.name}")


if __name__ == "__main__":
    unittest.main()
