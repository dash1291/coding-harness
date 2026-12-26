#!/usr/bin/env bash
set -euo pipefail

repo="$(cd "$(dirname "$0")" && pwd)"
claude="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
machine_file="${1:-}"

link() {
  local target="$1" path="$2"
  if [ -L "$path" ]; then
    ln -sfn "$target" "$path"
  elif [ -e "$path" ]; then
    echo "skipped $path: a real file is there, move it away first" >&2
    return
  else
    mkdir -p "$(dirname "$path")"
    ln -s "$target" "$path"
  fi
  echo "$path -> $target"
}

link "$repo/CLAUDE.md" "$claude/CLAUDE.md"
if [ -n "$machine_file" ]; then
  [ -f "$machine_file" ] || { echo "no such file: $machine_file" >&2; exit 1; }
  link "$(cd "$(dirname "$machine_file")" && pwd)/$(basename "$machine_file")" "$claude/machine.md"
fi
for skill in "$repo"/skills/*/; do
  link "${skill%/}" "$claude/skills/$(basename "$skill")"
done
for file in "$repo"/hooks/* "$repo"/agents/* "$repo"/scripts/*; do
  [ -e "$file" ] || continue
  link "$file" "$claude/$(basename "$(dirname "$file")")/$(basename "$file")"
done
