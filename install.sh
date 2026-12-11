#!/usr/bin/env bash
# Install all skills from acc-skills (Awesome Claude Code Skills) into ~/.claude/skills
set -e
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
SRC="$(cd "$(dirname "$0")" && pwd)/skills"
mkdir -p "$DEST"
cp -r "$SRC"/. "$DEST"/
echo "Installed $(ls "$SRC" | wc -l) skills to $DEST"
