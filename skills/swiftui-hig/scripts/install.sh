#!/bin/bash
# Set up the swiftui-hig skill. Safe to re-run.
#   1. copies the skill into ~/.claude/skills/swiftui-hig (when run from anywhere else, e.g. a clone)
#   2. downloads Apple's guidelines from developer.apple.com into apple/ (if not there yet)
# Flag: --replace (back up an existing install and replace it with this copy)
# Nothing is ever deleted: an existing install is backed up before being replaced.
set -euo pipefail

HERE="$(cd "$(dirname "$0")/.." && pwd -P)"
SKILLS_DIR="$HOME/.claude/skills"
TARGET="$SKILLS_DIR/swiftui-hig"
BACKUP="$HOME/.claude/skill-backups"
REPLACE=0
for arg in "$@"; do
  case "$arg" in
    --replace) REPLACE=1 ;;
    -h|--help)
      echo "Usage: bash install.sh [--replace]"
      echo "Copies the skill to ~/.claude/skills/swiftui-hig and downloads Apple's guidelines into it."
      echo "  --replace  back up an existing install to ~/.claude/skill-backups, then replace it"
      exit 0 ;;
    *) echo "unknown option: $arg" >&2; exit 2 ;;
  esac
done
STAMP="$(date +%Y%m%d-%H%M%S)"
mkdir -p "$SKILLS_DIR"

# 1. copy into ~/.claude/skills/swiftui-hig, then continue from there
if [ "$HERE" != "$(cd "$SKILLS_DIR" && pwd -P)/swiftui-hig" ]; then
  if [ -L "$TARGET" ] || [ -e "$TARGET" ]; then
    if [ "$REPLACE" = 0 ]; then
      echo "Already installed at $TARGET (with its own lessons and repairs)." >&2
      echo "To re-run setup there: bash \"$TARGET/scripts/install.sh\"" >&2
      echo "To replace it with this copy (the current install is backed up first): add --replace" >&2
      exit 1
    fi
    if [ -L "$TARGET" ]; then
      echo "Removed existing symlink $TARGET -> $(readlink "$TARGET")"
      rm "$TARGET"
    else
      mkdir -p "$BACKUP"
      mv "$TARGET" "$BACKUP/swiftui-hig-$STAMP"
      echo "Backed up the previous install to $BACKUP/swiftui-hig-$STAMP"
    fi
  fi
  mkdir -p "$TARGET"
  rsync -a --exclude '.git/' --exclude '.github/' --exclude '__pycache__/' --exclude '.staging/' \
        --exclude '.apple-old/' --exclude '.apple-trash/' --exclude '.cache/' --exclude '.update.lock' \
        --exclude '.claude/' --exclude '.DS_Store' --exclude '*:Zone.Identifier' \
        "$HERE/" "$TARGET/"
  echo "Copied the skill to $TARGET"
  exec /bin/bash "$TARGET/scripts/install.sh"
fi
SKILL="$HERE"
echo "Skill folder: $SKILL"

# 2. Apple's guidelines (downloaded, never shipped)
if [ ! -f "$SKILL/apple/meta.json" ]; then
  if ! command -v python3 >/dev/null 2>&1; then
    echo "python3 (3.9 or later) is required to download Apple's guidelines." >&2
    exit 1
  fi
  echo "Downloading Apple's Human Interface Guidelines and App Store Review Guidelines (about a minute)..."
  if ! python3 "$SKILL/scripts/update.py"; then
    echo "" >&2
    echo "The download from developer.apple.com didn't finish (usually a dropped connection)." >&2
    echo "The skill is installed; run this to finish setup:" >&2
    echo "  python3 \"$SKILL/scripts/update.py\"" >&2
    exit 1
  fi
fi

echo "Done. Start a new Claude Code session to load the skill (/swiftui-hig)."
