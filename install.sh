#!/bin/sh
# Copies the sdd skill and its three agents into a project.
# Usage: ./install.sh /path/to/project
set -eu
src=$(cd "$(dirname "$0")" && pwd)
target=${1:?usage: ./install.sh /path/to/project}
git -C "$target" rev-parse --show-toplevel >/dev/null || { echo "error: $target is not a git repository" >&2; exit 1; }
command -v python3 >/dev/null || { echo "error: python3 is required" >&2; exit 1; }
target=$(git -C "$target" rev-parse --show-toplevel)
mkdir -p "$target/.claude/skills/sdd/scripts" "$target/.claude/skills/sdd/templates" "$target/.claude/agents"
cp "$src/skills/sdd/SKILL.md" "$src/skills/sdd/large.md" "$src/skills/sdd/findings.md" "$src/skills/sdd/models.md" "$target/.claude/skills/sdd/"
cp "$src/skills/sdd/scripts/sdd.py" "$target/.claude/skills/sdd/scripts/"
cp "$src"/skills/sdd/templates/*.md "$target/.claude/skills/sdd/templates/"
cp "$src"/agents/*.md "$target/.claude/agents/"
# A session that attaches the project late may not list the skill, but it does read CLAUDE.md.
if ! grep -qs '\.claude/skills/sdd' "$target/CLAUDE.md"; then
  [ ! -s "$target/CLAUDE.md" ] || echo >> "$target/CLAUDE.md"
  cat >> "$target/CLAUDE.md" <<'MD'
To build something from a brief or a high-level spec, use the `sdd` skill. If it is
not listed, read `.claude/skills/sdd/SKILL.md` and follow it.
MD
fi
echo "installed in $target/.claude"
echo "next: commit it, write a brief, then run in Claude Code:  /sdd path/to/brief.md"
