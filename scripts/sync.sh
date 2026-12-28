#!/usr/bin/env bash
# Copy the official find-skills skill into this repo.
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
git clone --quiet --depth 1 https://github.com/vercel-labs/skills "$tmp/upstream"
# Stop before touching our copy if upstream moved or removed the skill.
test -f "$tmp/upstream/skills/find-skills/SKILL.md"
rm -rf plugins/find-skills/skills/find-skills
cp -R "$tmp/upstream/skills/find-skills" plugins/find-skills/skills/find-skills
cp "$tmp/upstream/LICENSE" plugins/find-skills/LICENSE
