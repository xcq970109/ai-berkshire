#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="${AGY_SKILLS_DIR:-$HOME/.gemini/config/skills}"

python3 "$ROOT/scripts/sync-agy-skills.py"
mkdir -p "$DEST"

for skill_dir in "$ROOT"/.agents/skills/*; do
  [ -d "$skill_dir" ] || continue
  name="$(basename "$skill_dir")"
  rm -rf "$DEST/$name"
  cp -R "$skill_dir" "$DEST/$name"
done

echo "Installed Antigravity skills to $DEST"
echo "Note: inside this repository, Antigravity automatically discovers .agents/skills/ without global installation."
