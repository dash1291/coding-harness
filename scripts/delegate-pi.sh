#!/usr/bin/env bash
set -euo pipefail

usage="usage: delegate-pi.sh <spec-file> <directory> [model]"
spec="${1:?$usage}"
directory="${2:?$usage}"
model="${3:-doubleword/Amazon-FMR/Ergo}"

env_file="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/delegate-pi.env"
if [ -f "$env_file" ]; then
  . "$env_file"
fi

gate="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/scripts/pi-gate.ts"

[ -f "$spec" ] || { echo "no such spec file: $spec" >&2; exit 1; }
command -v pi >/dev/null || { echo "pi is not on PATH" >&2; exit 1; }
[ -f "$gate" ] || { echo "no gate extension: $gate" >&2; exit 1; }
if [[ "$model" == doubleword/* ]] && [ -z "${DOUBLEWORD_API_KEY:-}" ]; then
  echo "DOUBLEWORD_API_KEY is not set" >&2
  exit 1
fi

spec="$(cd "$(dirname "$spec")" && pwd)/$(basename "$spec")"
cd "$directory"
git_dir="$(git rev-parse --absolute-git-dir)" || { echo "not a git checkout: $directory" >&2; exit 1; }
log="$git_dir/delegate-pi.log"
# Without this the Doubleword provider writes runs/<id>/observability.jsonl into the checkout.
export DOUBLEWORD_OBSERVABILITY_FILE="$git_dir/delegate-pi-observability.jsonl"

pi -p --no-session --model "$model" --extension "$gate" "@$spec" \
  "Implement the attached spec in the current directory. Change only what it covers. Run every check it names. Do not commit. End with: files changed, each check with its result, every departure from the spec, and open questions." \
  2>&1 | tee "$log"

echo "log: $log" >&2
