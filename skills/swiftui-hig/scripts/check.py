#!/usr/bin/env python3
"""Check the skill: Apple layer integrity, check format, rule citations, and coverage.

Usage: python3 scripts/check.py [--data DIR]                    # full report; exit 1 on problems
       python3 scripts/check.py [--data DIR] --gaps hig/buttons.md   # open Apple rules on that page
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from higkit import checker  # noqa: E402
from higkit.paths import SKILL, data_dir  # noqa: E402

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", help="data folder (default: this skill's folder)")
    parser.add_argument("--gaps", metavar="FILE", help="list open rules for one file, e.g. hig/buttons.md")
    args = parser.parse_args()
    sys.exit(checker.run(SKILL, gaps_for=args.gaps, data=data_dir(args.data)))
