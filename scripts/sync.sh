#!/usr/bin/env bash
# Copy skills from their source repos into this marketplace.
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

# copy_skill <owner/repo> <skill folder in that repo> <plugin name>
copy_skill() {
  local src="$tmp/${1//\//-}" dest="plugins/$3/skills/$3"
  git clone --quiet --depth 1 "https://github.com/$1" "$src"
  # Stop before touching our copy if the source moved or removed the skill.
  test -f "$src/$2/SKILL.md"
  rm -rf "$dest"
  cp -R "$src/$2" "$dest"
  cp "$src/LICENSE" "plugins/$3/LICENSE"
  # The skill's name has to match the plugin's.
  sed -i "0,/^name: .*/s//name: $3/" "$dest/SKILL.md"
}

copy_skill vercel-labs/skills skills/find-skills find-skills
copy_skill gapmiss/obsidian-plugin-skill .agents/skills/obsidian obsidian-plugin-dev
