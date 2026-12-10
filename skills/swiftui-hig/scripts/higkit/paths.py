"""Where the skill's code lives, and where its data (Apple's copy, lessons, pending repairs, log) goes.

- Plugin installs: SKILL.md passes `--data "${CLAUDE_PLUGIN_DATA}"`, Claude Code's own per-plugin folder
  (~/.claude/plugins/data/...) that survives plugin updates.
- Copied installs (~/.claude/skills/swiftui-hig): the data lives inside the skill folder itself.
"""
from __future__ import annotations

import os
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2]

TEMPLATES = {
    "lessons.md": "# Lessons\n\nThe user's corrections and preferences, newest last. Claude reads this at the start "
                  "of every use.\nFormat: `- YYYY-MM-DD: <lesson> (<context>)`. A lesson never overrides an Apple rule.\n",
    "pending.md": "# Pending repairs\n\nWritten by `scripts/update.py` when Apple changes or removes a rule a check "
                  "enforces, or adds a rule no check covers. Claude reads this at the start of every use, repairs "
                  "with the user's OK, and deletes each item once fixed.\n",
    "CHANGELOG.md": "# Changelog\n\nWhat each refresh of Apple's guidance changed, newest first. Written by "
                    "`scripts/update.py`.\n",
}


def data_dir(arg: str | None = None) -> Path:
    """`--data`, else $SWIFTUI_HIG_DATA, else the skill folder. An empty value, or an unexpanded
    `${CLAUDE_PLUGIN_DATA}` when the skill isn't running as a plugin, also means the skill folder."""
    for value in (arg, os.environ.get("SWIFTUI_HIG_DATA")):
        if value and value.strip() and "${" not in value:
            return Path(value).expanduser().resolve()
    return SKILL


def ensure_data(data: Path) -> None:
    """Create the data folder and its starter files if they don't exist yet."""
    data.mkdir(parents=True, exist_ok=True)
    for name, text in TEMPLATES.items():
        if not (data / name).exists():
            (data / name).write_text(text, encoding="utf-8")
