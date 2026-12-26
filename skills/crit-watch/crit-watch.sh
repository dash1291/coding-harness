#!/bin/bash
# Usage:
#   crit-watch.sh <review.json> [interval-seconds] [quiet-seconds]
#     Prints one line per batch of new reviewer comments and replies, once no
#     new one has arrived for quiet-seconds. Comments and replies present at
#     start count as seen.
#   crit-watch.sh --pending <review.json>
#     Prints each thread whose last message is not the agent's.
set -u
agent=${CRIT_WATCH_AGENT_AUTHOR:-Claude Code}

threads='def threads: [(.files // {} | to_entries[] | .value.comments // []), (.review_comments // [])] | flatten | .[];'

if [ "${1:-}" = "--pending" ]; then
  jq -r --arg agent "$agent" "$threads"'
    threads | ((.replies // []) | if length > 0 then last else null end) as $last
    | ($last // .) as $m | select($m.author != $agent)
    | "\(.id) \($m.created_at) \($m.author): \($m.body | gsub("\n"; " ") | .[0:80])"
  ' "$2"
  exit
fi

review=$1
interval=${2:-${CRIT_WATCH_INTERVAL:-5}}
quiet=${3:-${CRIT_WATCH_QUIET:-0}}

list() {
  jq -r --arg agent "$agent" "$threads"'
    threads |
      (select(.author != $agent) | "comment \(.id)"),
      (.id as $p | (.replies // [])[] | select(.author != $agent) | "reply \(.id) in \($p)")
  ' "$review" 2>/dev/null | sort
}

seen=$(list)
pending=""
last_new=0
while true; do
  current=$(list)
  if [ -n "$current" ]; then
    new=$(comm -13 <(printf '%s\n' "$seen") <(printf '%s\n' "$current") | sed '/^$/d')
    if [ -n "$new" ]; then
      pending=$(printf '%s\n%s\n' "$pending" "$new" | sed '/^$/d' | sort -u)
      seen=$(printf '%s\n%s\n' "$seen" "$new" | sed '/^$/d' | sort -u)
      last_new=$(date +%s)
    fi
  fi
  if [ -n "$pending" ] && [ $(( $(date +%s) - last_new )) -ge "$quiet" ]; then
    echo "$(printf '%s\n' "$pending" | wc -l | tr -d ' ') new: $(printf '%s' "$pending" | paste -sd ';' -)"
    pending=""
  fi
  sleep "$interval"
done
