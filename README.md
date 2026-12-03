# coding-harness

My Claude Code set-up: the instructions every session gets, the skills I wrote, and the hooks that guard a few things. It is the working copy I use every day, shared as is. Take what is useful.

## What is here

| Path | What |
|---|---|
| `CLAUDE.md` | Instructions for every session |
| `skills/arch-review` | Drafts an architecture review as one HTML file for inline review |
| `skills/conventional-commit` | Commit messages in Conventional Commits form |
| `skills/repo-docs` | Writes or updates a repository's `docs/` page for a change, checks it against the code, and has a fresh subagent test it |
| `skills/ticket` | Files work for later as GitHub issues in one repo |
| `skills/weekly-retro` | Reviews a week of transcripts and proposes up to three harness changes as one pull request |
| `hooks/allow-readonly-bash.sh` | PreToolUse: auto-approves clearly read-only shell commands, never denies |
| `hooks/block-stale-infra.py` | PreToolUse: refuses `pulumi` and `aws` commands on a checkout behind origin |
| `hooks/require-finished-todos.py` | Stop: refuses to end a turn while a to-do is neither completed nor recorded as blocked |
| `agents/headline-copywriter.md` | A subagent for headlines |
| `link.sh` | Links all of the above into `~/.claude` |

## Using it

```sh
git clone https://github.com/dash1291/coding-harness.git
cd coding-harness
./link.sh                      # or: ./link.sh path/to/your-machine.md
```

`link.sh` never replaces a real file. It names anything it skipped so you can move it away and run it again. Because the paths under `~/.claude` are links, edits to the files here take effect in the next session.

`CLAUDE.md` ends by importing `~/.claude/machine.md`, a place for instructions that are true of one machine only. Pass a file to `link.sh` to link it there, or leave it out.

Hooks and the task list are switched on in `~/.claude/settings.json`, which is not part of this repo:

```json
{
  "env": { "CLAUDE_CODE_ENABLE_TODO_TOOLS": "1" },
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          { "type": "command", "command": "bash ~/.claude/hooks/allow-readonly-bash.sh" },
          { "type": "command", "command": "python3 ~/.claude/hooks/block-stale-infra.py" }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          { "type": "prompt", "prompt": "<the prompt below>" }
        ]
      }
    ]
  }
}
```

The `Stop` hook enforces the claims rule in `CLAUDE.md`: a small model reads each final reply and sends the agent back when a claim names no check. Its prompt:

```text
You check one reply from a coding agent before it reaches the user. Hook input: $ARGUMENTS

If stop_hook_active is true, return {"ok": true}.

Read last_assistant_message. Find claims about current state: that something is fixed, works, passes, is deployed, merged, or verified, that something exists or is gone, or that something is the cause of a problem. A claim is supported when the reply names the check behind it (a command, test, query, file read, or browser step) and its result, or marks the claim "unchecked" or as a hypothesis. Plans, proposals, questions, opinions, and statements of what the agent will do next are not claims.

If there are no claims, or every claim is supported, return {"ok": true}. Otherwise return {"ok": false, "reason": "<quote each unsupported claim, then: name the check and its result, run the check now, or mark the claim unchecked>"}. Do not judge whether a claim is true, only whether it is supported.
```

## Things to change before you rely on it

- **`skills/ticket` and the "Tasks" section of `CLAUDE.md`** name my private tickets repo and my project labels. Put your own repo and labels there.
- **`hooks/require-finished-todos.py` is not registered above.** To try it, add it as a `Stop` hook. With `STOP_HOOK_OBSERVE=1` in front of the command it only logs what it would have blocked, to `~/.claude/stop-hook.log`.
- **`hooks/block-stale-infra.py`** only matters if your sessions run `pulumi` or `aws`.
