#!/bin/sh
# Copies the sdd skill and its two reviewer agents into a project.
# Usage: ./install.sh /path/to/project
set -eu
src=$(cd "$(dirname "$0")" && pwd)
target=${1:?usage: ./install.sh /path/to/project}
git -C "$target" rev-parse --show-toplevel >/dev/null || { echo "error: $target is not a git repository" >&2; exit 1; }
command -v python3 >/dev/null || { echo "error: python3 is required" >&2; exit 1; }
target=$(git -C "$target" rev-parse --show-toplevel)
mkdir -p "$target/.claude/skills/sdd/scripts" "$target/.claude/skills/sdd/templates" "$target/.claude/agents"
cp "$src/skills/sdd/SKILL.md" "$target/.claude/skills/sdd/"
cp "$src/skills/sdd/scripts/sdd.py" "$target/.claude/skills/sdd/scripts/"
cp "$src"/skills/sdd/templates/*.md "$target/.claude/skills/sdd/templates/"
cp "$src"/agents/*.md "$target/.claude/agents/"
echo "installed in $target/.claude"
echo "next: commit it, write a brief, then run in Claude Code:  /sdd path/to/brief.md"
