#!/usr/bin/env python3
"""Stop hook: the turn cannot end while a to-do this session created is neither
completed nor recorded as blocked with a cause.

Reads the session's own task list, which Claude Code keeps as one JSON file per
task under <config dir>/tasks/<session id>/. A task counts as blocked when its
metadata has a non-empty "blocked_by". Blocks with exit code 2 and the reason on
stderr, so Claude sees which to-dos are open. Any failure to read the list lets
the turn end: this hook must never trap a session. Every decision is appended to
a log, one JSON object per line.

With STOP_HOOK_OBSERVE=1 it never blocks: it logs "would-block" and lets the
turn end, to measure how often sessions stop with open to-dos.
"""
import json
import os
import sys
import time
from pathlib import Path

CONFIG_DIR = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
LOG_PATH = Path(os.environ.get("STOP_HOOK_LOG") or CONFIG_DIR / "stop-hook.log")


def log(session_id, decision, open_tasks=(), note=""):
    entry = {
        "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "session": session_id,
        "decision": decision,
        "open": [task["id"] for task in open_tasks],
    }
    if note:
        entry["note"] = note
    try:
        with LOG_PATH.open("a") as handle:
            handle.write(json.dumps(entry) + "\n")
    except OSError:
        pass


def read_tasks(session_id):
    list_id = os.environ.get("CLAUDE_CODE_TASK_LIST_ID") or session_id
    directory = CONFIG_DIR / "tasks" / list_id
    tasks = []
    for path in sorted(directory.glob("*.json"), key=lambda p: int(p.stem) if p.stem.isdigit() else 0):
        tasks.append(json.loads(path.read_text()))
    return tasks


def is_open(task):
    if task.get("status") == "completed":
        return False
    blocked_by = (task.get("metadata") or {}).get("blocked_by")
    return not (isinstance(blocked_by, str) and blocked_by.strip())


def main():
    session_id = ""
    try:
        data = json.load(sys.stdin)
        session_id = data.get("session_id", "")
        tasks = read_tasks(session_id) if session_id else []
    except (OSError, ValueError) as exc:
        log(session_id, "could-not-check", note=str(exc))
        return 0

    open_tasks = [task for task in tasks if is_open(task)]
    if not open_tasks:
        log(session_id, "allowed" if tasks else "allowed-no-tasks")
        return 0

    if os.environ.get("STOP_HOOK_OBSERVE") == "1":
        log(session_id, "would-block", open_tasks)
        return 0

    log(session_id, "blocked", open_tasks)
    lines =[f"  #{task.get('id')} [{task.get('status')}] {task.get('subject')}" for task in open_tasks]
    sys.stderr.write(
        f"{len(open_tasks)} to-do(s) are neither completed nor recorded as blocked:\n"
        + "\n".join(lines)
        + "\nGo back to the list. Finish each one that can be finished and mark it completed."
        " For one that cannot be finished, try one workaround first; if that fails, record the cause"
        ' and who can remove it with TaskUpdate metadata {"blocked_by": "<cause; who can remove it>"}.'
        " A to-do that waits on the user's answer is blocked by that question: record it the same way,"
        " then ask. Do not mark a to-do completed or blocked just to end the turn.\n"
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
