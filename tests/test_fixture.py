"""Regression test: the real checks must keep finding the problems planted in tests/fixture-app (see EXPECTED.md)."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "swiftui-hig"
sys.path.insert(0, str(SKILL / "scripts"))

from higkit.scan import scan  # noqa: E402

# Planted problem number (EXPECTED.md) -> check IDs, any of which counts as caught by the scanner.
# Problems found by reading rather than by a pattern (13: missing usage description, 17: no
# confirmation) are left to the audit workflow and are not listed here.
EXPECTED = {
    1: {"APPLE-01"}, 2: {"PRES-01"}, 3: {"A11Y-05", "A11Y-13"}, 4: {"LAYOUT-01"}, 5: {"COLOR-01"},
    6: {"TYPE-01", "TYPE-04"}, 7: {"A11Y-01"}, 8: {"CTRL-02"}, 9: {"CONSIST-02"},
    10: {"WRITE-01", "CONSIST-03"}, 11: {"APPLE-02"}, 12: {"CTRL-05"}, 14: {"CONSIST-04"},
    15: {"APPLE-10"}, 16: {"COLOR-03", "PRIV-11"}, 18: {"GLASS-05"}, 19: {"IPAD-01", "REVIEW-01"},
    20: {"CONSIST-08"}, 21: {"A11Y-03"},
}


class FixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = scan(ROOT / "tests" / "fixture-app", SKILL, platforms={"iOS", "iPadOS"}, limit=50)
        cls.fired = set(re.findall(r"^([A-Z0-9]+-\d+) \[", cls.report, re.M))

    def test_every_planted_problem_is_caught(self):
        missed = {n: ids for n, ids in EXPECTED.items() if not ids & self.fired}
        self.assertEqual(missed, {}, f"planted problems not caught: {missed}")

    def test_all_three_icon_only_buttons_are_flagged(self):
        a11y01 = [l for l in self.report.split("\n") if l.startswith("  ") and "label:" in l]
        self.assertGreaterEqual(len(a11y01), 3, self.report)

    def test_custom_title_font_scaling_is_flagged(self):
        # Problem 14 has two parts: CONSIST-04 catches the second typeface; TYPE-02 must catch that a 28 pt
        # custom title without relativeTo: grows at the body style's rate.
        lines = self.report.split("\n")
        start = next(i for i, l in enumerate(lines) if l.startswith("TYPE-02 ["))
        block = []
        for line in lines[start + 1:]:
            if not line.startswith("  "):
                break
            block.append(line)
        self.assertTrue(any("Avenir-Heavy" in l for l in block), "\n".join(block))

    def test_macos_only_checks_are_skipped_for_ios(self):
        self.assertNotIn("MAC-", self.report)


if __name__ == "__main__":
    unittest.main()
