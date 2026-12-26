#!/usr/bin/env python3
"""PreToolUse hook on Edit, Write and NotebookEdit: the session that plans a
change does not write its code.

Refuses an edit to a file inside a git checkout unless the file is Markdown,
the call comes from a subagent, or the session has a marker file at
<config dir>/direct-edits/<session id>. Refuses with exit code 2 and the reason
on stderr, so Claude sees what to do instead. Any failure to read the input
lets the edit through: this hook must never trap a session. Every decision is
appended to a log, one JSON object per line.

With DELEGATION_HOOK_OBSERVE=1 it never refuses: it logs "would-refuse".
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

CONFIG_DIR = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
LOG_PATH = Path(os.environ.get("DELEGATION_HOOK_LOG") or CONFIG_DIR / "delegation-hook.log")
MARKER_DIR = CONFIG_DIR / "direct-edits"
MARKDOWN = {".md", ".mdx"}


def log(session_id, decision, file_path=""):
    entry = {
        "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "session": session_id,
        "decision": decision,
        "file": file_path,
    }
    try:
        with LOG_PATH.open("a") as handle:
            handle.write(json.dumps(entry) + "\n")
    except OSError:
        pass


def in_git_checkout(path):
    directory = path.parent
    while not directory.is_dir() and directory != directory.parent:
        directory = directory.parent
    result = subprocess.run(
        ["git", "-C", str(directory), "rev-parse", "--is-inside-work-tree"],
        capture_output=True,
        text=True,
    )
    return result.returncode == 0 and result.stdout.strip() == "true"


def main():
    session_id = ""
    file_path = ""
    try:
        data = json.load(sys.stdin)
        session_id = data.get("session_id", "")
        tool_input = data.get("tool_input") or {}
        file_path = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
        if not file_path:
            log(session_id, "allowed-no-file")
            return 0
        path = Path(file_path)
        if not path.is_absolute():
            path = Path(data.get("cwd") or os.getcwd()) / path

        if data.get("agent_id"):
            decision = "allowed-subagent"
        elif path.suffix.lower() in MARKDOWN:
            decision = "allowed-markdown"
        elif not in_git_checkout(path):
            decision = "allowed-outside-git"
        elif session_id and (MARKER_DIR / session_id).exists():
            decision = "allowed-marker"
        else:
            decision = "refused"
    except (OSError, ValueError) as exc:
        log(session_id, f"could-not-check: {exc}", file_path)
        return 0

    if decision != "refused":
        log(session_id, decision, file_path)
        return 0

    if os.environ.get("DELEGATION_HOOK_OBSERVE") == "1":
        log(session_id, "would-refuse", file_path)
        return 0

    log(session_id, "refused", file_path)
    marker = MARKER_DIR / session_id
    sys.stderr.write(
        f"Not edited: {file_path}\n"
        "The session that plans a change does not write its code. Write the change as a spec"
        " (scope, files, and the checks that prove it done) in a Markdown file, run"
        " ~/.claude/scripts/delegate-pi.sh <spec-file> <directory> as a background command,"
        " then review the diff against the spec and run its checks yourself."
        " Do not make the edit through the shell instead.\n"
        "Only if the user has told you in this conversation to make this change yourself:"
        f" run `mkdir -p {MARKER_DIR} && touch {marker}` and repeat the edit.\n"
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
