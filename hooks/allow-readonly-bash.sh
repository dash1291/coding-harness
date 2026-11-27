#!/usr/bin/env bash
# PreToolUse hook for Bash.
# Emits permissionDecision=allow ONLY for clearly read-only inspection commands
# (including compound ones: &&, ||, ;, |). Anything else prints nothing and
# exits 0 -> falls through to normal permission handling. It never emits "deny",
# so it can only auto-approve, never block.

input=$(cat)
cmd=$(printf '%s' "$input" | jq -r '.tool_input.command // empty' 2>/dev/null)
[ -z "$cmd" ] && exit 0

allow() {
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"allow","permissionDecisionReason":"read-only inspection command"}}'
  exit 0
}
fallthrough() { exit 0; }

# Reject outright (fall through) if the command can write/redirect/expand opaquely.
case "$cmd" in
  *'`'*|*'$('*|*'>'*|*'<'*) fallthrough ;;   # backticks, cmd-subst, redirects
esac

# Split into segments on shell separators, evaluate each independently.
seg_stream=$(printf '%s' "$cmd" | tr '\n' ' ' | sed -E 's/(\|\||&&|;|\|)/\n/g')

while IFS= read -r seg; do
  # trim whitespace
  seg="${seg#"${seg%%[![:space:]]*}"}"
  seg="${seg%"${seg##*[![:space:]]}"}"
  [ -z "$seg" ] && continue

  # strip leading VAR=value assignments (e.g. FOO=bar grep ...)
  while printf '%s' "$seg" | grep -Eq '^[A-Za-z_][A-Za-z0-9_]*=[^[:space:]]*[[:space:]]+'; do
    seg=$(printf '%s' "$seg" | sed -E 's/^[A-Za-z_][A-Za-z0-9_]*=[^[:space:]]*[[:space:]]+//')
  done
  [ -z "$seg" ] && continue

  head=$(printf '%s' "$seg" | awk '{print $1}')
  sub=$(printf '%s' "$seg" | awk '{print $2}')

  case "$head" in
    # shell/text utilities with no write side-effects
    cd|ls|cat|head|tail|wc|jq|echo|printf|sort|uniq|cut|tr|nl|sleep|true|false|dirname|basename|date|pwd|grep|egrep|fgrep|rg)
      : ;;
    git)
      case "$sub" in
        log|show|diff|status|grep|branch|ls-files|ls-remote|rev-parse|rev-list|describe|blame|shortlog|reflog|cat-file|show-ref|symbolic-ref|for-each-ref|merge-base|name-rev|whatchanged) : ;;
        *) fallthrough ;;
      esac ;;
    gh)
      third=$(printf '%s' "$seg" | awk '{print $3}')
      case "$sub $third" in
        "run view"|"run list"|"run watch"|"pr view"|"pr list"|"pr diff"|"pr checks"|"pr status"|"issue view"|"issue list"|"workflow list"|"workflow view") : ;;
        *) fallthrough ;;
      esac ;;
    *)
      fallthrough ;;
  esac
done <<EOF
$seg_stream
EOF

allow
