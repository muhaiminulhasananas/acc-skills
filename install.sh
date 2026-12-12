#!/usr/bin/env bash
# Install all skills and agents from acc-skills (Awesome Claude Code Skills)
# Skills go to ~/.claude/skills, agents go to ~/.claude/agents
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
SKILLS_DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
AGENTS_DEST="${CLAUDE_AGENTS_DIR:-$HOME/.claude/agents}"
mkdir -p "$SKILLS_DEST" "$AGENTS_DEST"
cp -r "$ROOT/skills"/. "$SKILLS_DEST"/
cp "$ROOT/agents"/*.md "$AGENTS_DEST"/
echo "Installed $(ls "$ROOT/skills" | wc -l) skills to $SKILLS_DEST"
echo "Installed $(ls "$ROOT/agents" | wc -l) agents to $AGENTS_DEST"
