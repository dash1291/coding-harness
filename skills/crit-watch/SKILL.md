---
name: crit-watch
description: Answer each Crit comment as soon as the reviewer posts it, without waiting for Finish Review. Use whenever this session has a Crit review open (started with crit, crit preview, crit live, crit plan or arch-review).
---

# Crit watch

Ashish wants every comment answered in its thread within seconds of posting it, not in a batch after Finish Review. This skill runs alongside the `crit` skill and overrides its rule against reading the review file before Finish Review: reading it to answer comments is the point.

## Steps

1. **Find the review.** Once `crit` runs in the background, run `crit status --json` from the directory `crit` was started in. Take `review_file` and `id` from the entry in `sessions` whose `args` match the review you started. Done when you hold both.
2. **Arm the watcher.** Start a Monitor with `timeout_ms` 1800000 and the command `~/.claude/skills/crit-watch/crit-watch.sh <review_file> 5 0`. Each event line names new comments (`comment <id>`) and replies (`reply <id> in <thread-id>`).
3. **Catch up.** Right after every arm, run `~/.claude/skills/crit-watch/crit-watch.sh --pending <review_file>`. The watcher counts comments present at start as seen, so this is the only way to see what arrived while nothing was watching. Answer every thread it lists, as in step 4.
4. **Answer each event.** Read the thread from `review_file` (`.files[].comments[]` and `.review_comments[]`, each with `.replies[]`) and reply in it with `crit comment --session <id> --author 'Claude Code' --reply-to <thread-id> '<answer>'`. A plain acknowledgement ("ok", "cool") needs no reply. Leave resolving to Ashish: pass `--resolve` only when he asks. Done when `--pending` lists only acknowledgements.
5. **Hold doc edits for Finish Review.** Editing the reviewed file reloads the page under him. Collect the agreed edits and make them when the `crit` command returns; threads you already answered need no second reply then.
6. **Re-arm on expiry.** When the Monitor expires and the review is still open, repeat steps 2 and 3.
7. **Stop.** When the review closes or the daemon stops (`crit status --json` shows `daemon.running` false), stop the Monitor.

## Settings

The watcher takes `[interval-seconds] [quiet-seconds]` as arguments, or `CRIT_WATCH_INTERVAL` and `CRIT_WATCH_QUIET`. Ashish chose a 5s interval and no quiet window (2026-12-03); keep `5 0` unless he changes it. `CRIT_WATCH_AGENT_AUTHOR` (default `Claude Code`) is the author whose messages count as the agent's own.
