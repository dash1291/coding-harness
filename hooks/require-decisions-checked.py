#!/usr/bin/env python3
"""PreToolUse hook on Agent and Task: an implementer starts only on a spec with a
"Decisions checked" section.

Refuses with exit code 2 and the reason on stderr, so Claude sees what to do
instead. Any failure to read the input lets the call through: this hook must
never trap a session. The hook checks that the section exists, not what it says.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

MAX_LINES = 40
HEADING = re.compile(r"^#+\s*decisions checked", re.IGNORECASE | re.MULTILINE)
ABS_PATH = re.compile(r"(?<![\w.~])/[^\s'\"`<>()\[\],;:]+")
BACKTICKED = re.compile(r"`([^`\s]+)`")


def git(directory, *args):
    return subprocess.run(
        ["git", "-C", str(directory), *args], capture_output=True, text=True
    )


def prompt_paths(prompt):
    for match in ABS_PATH.findall(prompt):
        yield Path(match.rstrip(".").rstrip("/") or "/")


def find_target_directory(paths):
    for path in paths:
        if path.is_dir() and git(path, "rev-parse", "--is-inside-work-tree").stdout.strip() == "true":
            return path
    return None


def spec_files(spec_text, directory, ref):
    seen = []
    for token in BACKTICKED.findall(spec_text):
        if "/" not in token or token.startswith("/") or not Path(token).suffix:
            continue
        exists = git(directory, "cat-file", "-e", f"{ref}:{token}").returncode == 0
        if exists and token not in seen:
            seen.append(token)
    return seen


def docs_mentioning(directory, ref, basename):
    result = git(directory, "grep", "-l", "-F", basename, ref, "--", "docs")
    prefix = f"{ref}:"
    paths = [line[len(prefix):] for line in result.stdout.splitlines() if line.startswith(prefix)]
    return sorted(paths, key=lambda path: (not path.startswith("docs/adr/"), path))


def findings(spec_text, directory):
    has_origin_main = git(directory, "rev-parse", "--verify", "-q", "origin/main").returncode == 0
    ref = "origin/main" if has_origin_main else "HEAD"
    lines = []
    for file in spec_files(spec_text, directory, ref):
        lines.append(f"{file} (git log -3 {ref}):")
        log = git(directory, "log", "-3", "--format=%h %ad %s", "--date=short", ref, "--", file)
        for entry in log.stdout.splitlines():
            lines.append(f"  {entry}")
        for doc in docs_mentioning(directory, ref, Path(file).name):
            lines.append(f"  mentioned in {doc}")
    if len(lines) > MAX_LINES:
        lines = lines[:MAX_LINES] + ["  (truncated)"]
    return lines


def deny(message):
    sys.stderr.write(message + "\n")
    return 2


def main():
    try:
        data = json.load(sys.stdin)
        tool_input = data.get("tool_input") or {}
        if tool_input.get("subagent_type") != "implementer":
            return 0
        prompt = tool_input.get("prompt") or ""
        paths = list(prompt_paths(prompt))
        spec = next((p for p in paths if p.suffix == ".md" and p.is_file()), None)
        if spec is None:
            return deny("An implementer prompt names its spec file (CLAUDE.md, Delegation).")
        spec_text = spec.read_text(errors="ignore")
        if HEADING.search(spec_text):
            return 0
        directory = find_target_directory(paths)
        found = findings(spec_text, directory) if directory else []
    except (OSError, ValueError, subprocess.SubprocessError):
        return 0

    message = (
        f"Not started: {spec} has no \"Decisions checked\" section (CLAUDE.md, Delegation). "
        "Add one: the files the change touches; what docs/adr/, docs/ and the commit history "
        "show for them; how the change honours each, or that it reverses one and has Ashish's go."
    )
    if found:
        message += "\nWhat the hook found for the files the spec names:\n" + "\n".join(found)
    return deny(message)


if __name__ == "__main__":
    sys.exit(main())
