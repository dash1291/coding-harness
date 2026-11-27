#!/usr/bin/env python3
"""PreToolUse hook: refuse pulumi and aws commands on a checkout behind origin.

Runs git fetch for the current branch first, so the comparison is against the
remote's real tip. Allows commands outside a git repository, and allows a local
branch that is ahead of origin (unpushed local work). Blocks detached HEAD,
branches with no remote counterpart, branches behind origin, and diverged
branches, with exit code 2 so Claude sees the reason.
"""
import json
import re
import shlex
import subprocess
import sys

TRIGGER = re.compile(r"(^|[\s;&|(])(pulumi|aws)(\s|$)")


def git(cwd, *args, timeout=30):
    try:
        out = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError) as exc:
        return 1, "", str(exc)
    return out.returncode, out.stdout.strip(), out.stderr.strip()


def block(reason):
    sys.stderr.write(f"Blocked: {reason} Run git fetch and check out the branch at origin's tip first.\n")
    return 2


def main():
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    if data.get("tool_name") != "Bash":
        return 0
    command = data.get("tool_input", {}).get("command", "")
    if not TRIGGER.search(command):
        return 0
    cwd = data.get("cwd") or "."
    first = re.split(r"\s*(?:&&|;)\s*", command, maxsplit=1)[0]
    try:
        tokens = shlex.split(first)
    except ValueError:
        tokens = first.split()
    if len(tokens) > 1 and tokens[0] == "cd":
        cwd = tokens[1]

    rc, inside, _ = git(cwd, "rev-parse", "--is-inside-work-tree")
    if rc != 0 or inside != "true":
        return 0
    rc, branch, _ = git(cwd, "rev-parse", "--abbrev-ref", "HEAD")
    if rc != 0 or branch == "HEAD":
        return block("this checkout is on a detached HEAD, not a branch.")
    rc, _, err = git(cwd, "fetch", "--quiet", "origin", branch, timeout=60)
    if rc != 0:
        return block(f"could not fetch origin/{branch} ({err.splitlines()[-1] if err else 'unknown error'}).")
    rc, local, _ = git(cwd, "rev-parse", "HEAD")
    rc2, remote, _ = git(cwd, "rev-parse", f"origin/{branch}")
    if rc2 != 0:
        return block(f"branch {branch} has no counterpart on origin; it was never pushed.")
    if local == remote:
        return 0
    behind = git(cwd, "rev-list", "--count", f"HEAD..origin/{branch}")[1]
    ahead = git(cwd, "rev-list", "--count", f"origin/{branch}..HEAD")[1]
    if behind == "0":
        return 0
    if ahead == "0":
        return block(f"branch {branch} is {behind} commit(s) behind origin.")
    return block(f"branch {branch} has diverged from origin ({ahead} ahead, {behind} behind).")


if __name__ == "__main__":
    sys.exit(main())
