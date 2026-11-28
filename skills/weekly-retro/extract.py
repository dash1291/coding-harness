#!/usr/bin/env python3
"""Print the friction signals in recent Claude Code transcripts as markdown."""
import argparse
import collections
import datetime
import json
import pathlib
import re
import sys

# Sessions started by tools (claude-mem's observer, hook trials under /tmp), not by a person.
EXCLUDED_PROJECTS = ("claude-mem-observer-sessions", "-private-tmp-")
HUMAN_SOURCES = ("typed", "sdk", "queued")
ATTACH_MARKER = "<!-- attach -->"


def clip(text, limit):
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def cell(text, limit):
    return clip(text, limit).replace("|", "\\|")


def entries(path):
    with path.open(errors="replace") as handle:
        for number, line in enumerate(handle, 1):
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if isinstance(entry, dict):
                yield number, entry


def blocks(content, kind):
    if not isinstance(content, list):
        return []
    return [b for b in content if isinstance(b, dict) and b.get("type") == kind]


def texts(content):
    if isinstance(content, str):
        return [content]
    return [b.get("text", "") for b in blocks(content, "text")]


def describe(tool_use):
    given = tool_use.get("input") or {}
    detail = given.get("command") or given.get("file_path") or given.get("skill") or given.get("url") or ""
    return tool_use.get("name", "?"), str(detail)


def command_head(tool, detail):
    if tool != "Bash":
        return tool
    words = detail.split()
    head = words[:1]
    if len(words) > 1 and re.fullmatch(r"[a-z][\w-]*", words[1]):
        head.append(words[1])
    return " ".join(head) or "Bash"


def error_head(body):
    body = body if isinstance(body, str) else json.dumps(body)
    body = re.sub(r"^Exit code \d+\s*", "", body).strip() or "exit code only"
    return clip(re.sub(r"\d+", "N", body.splitlines()[0]), 60)


def in_window(entry, cutoff):
    stamp = entry.get("timestamp")
    if not stamp:
        return True
    try:
        return datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00")) >= cutoff
    except ValueError:
        return True


def permission_outcome(decision):
    if not isinstance(decision, dict):
        return None
    if decision.get("source") == "user_temporary":
        return "asked, allowed"
    if decision.get("source") == "user_reject":
        return "asked, refused"
    if decision.get("decision") == "reject":
        return "blocked"
    return None


def new_session():
    return {"title": "", "cwd": "", "path": "", "stamps": [], "typed": [], "interrupts": [], "stop": [], "permissions": [], "errors": []}


def when(session):
    days = sorted({stamp[5:10] for stamp in session["stamps"]})
    return days[0] if len(days) == 1 else f"{days[0]} to {days[-1]}" if days else ""


def scan(path, session, short, cutoff, is_subagent):
    calls = {}
    last_call = ("", "")
    after_interrupt = False
    for number, entry in entries(path):
        kind = entry.get("type")
        if kind == "ai-title" and not is_subagent:
            session["title"] = entry.get("aiTitle") or session["title"]
            continue
        content = (entry.get("message") or {}).get("content")
        if kind == "assistant":
            for tool_use in blocks(content, "tool_use"):
                last_call = calls[tool_use.get("id")] = describe(tool_use)
            continue
        if kind != "user" or not in_window(entry, cutoff):
            continue
        ref = f"{short}:{number}" + (" (subagent)" if is_subagent else "")
        session["cwd"] = session["cwd"] or entry.get("cwd", "")
        if entry.get("timestamp"):
            session["stamps"].append(entry["timestamp"])
        for text in texts(content):
            if text.startswith("[Request interrupted by user"):
                session["interrupts"].append((ref, last_call))
                after_interrupt = True
            elif text.startswith("Stop hook feedback:"):
                hook, _, reason = text[len("Stop hook feedback:"):].strip().partition("]: ")
                session["stop"].append((ref, hook.lstrip("["), reason))
            elif entry.get("turnOrigin") == "human" and entry.get("promptSource") in HUMAN_SOURCES:
                typed = text.replace(ATTACH_MARKER, "", 1).strip()
                session["typed"].append((ref, typed, after_interrupt))
                after_interrupt = False
        outcome = permission_outcome(entry.get("permissionDecision"))
        for result in blocks(content, "tool_result"):
            tool, detail = calls.get(result.get("tool_use_id"), ("?", ""))
            if outcome:
                decision = entry["permissionDecision"]
                reason = decision.get("classifierCategory") or decision.get("reasonCode") or ""
                session["permissions"].append((ref, outcome, tool, detail, reason))
            elif result.get("is_error"):
                session["errors"].append((ref, tool, error_head(result.get("content"))))


def collect(projects_dir, days):
    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)
    sessions = collections.defaultdict(new_session)
    skipped = 0
    for path in sorted(projects_dir.rglob("*.jsonl")):
        if datetime.datetime.fromtimestamp(path.stat().st_mtime, datetime.timezone.utc) < cutoff:
            continue
        project = path.relative_to(projects_dir).parts[0]
        if any(marker in project for marker in EXCLUDED_PROJECTS):
            skipped += 1
            continue
        is_subagent = "subagents" in path.parts
        session_id = path.parts[path.parts.index("subagents") - 1] if is_subagent else path.stem
        session = sessions[session_id]
        if not is_subagent:
            session["path"] = str(path)
        scan(path, session, session_id[:8], cutoff, is_subagent)
    return sessions, skipped, cutoff


def friction(session):
    refused = sum(1 for p in session["permissions"] if p[1] != "asked, allowed")
    return 3 * len(session["interrupts"]) + 2 * len(session["stop"]) + 2 * refused + len(session["permissions"])


def grouped(rows, key):
    groups = collections.defaultdict(list)
    for row in rows:
        groups[key(row)].append(row)
    return sorted(groups.items(), key=lambda item: -len(item[1]))


def session_count(rows):
    return len({row[0][:8] for row in rows})


def render(sessions, skipped, cutoff, days):
    active = {k: s for k, s in sessions.items() if any(s[f] for f in ("typed", "interrupts", "stop", "permissions", "errors"))}
    ordered = sorted(active.items(), key=lambda item: -friction(item[1]))
    out = [f"# Transcript signals, last {days} days (since {cutoff:%Y-%m-%d %H:%M} UTC)", ""]
    out.append(f"{len(active)} sessions with activity. {skipped} transcripts of tool-run sessions skipped.")
    outcomes = collections.Counter(row[1] for s in active.values() for row in s["permissions"])
    out.append(
        f"Totals: {sum(len(s['interrupts']) for s in active.values())} interrupts, "
        f"{sum(len(s['stop']) for s in active.values())} stop hook blocks, "
        f"{outcomes['asked, allowed'] + outcomes['asked, refused']} permission prompts, {outcomes['blocked']} blocks."
    )
    out.append("A reference such as `73a8b9de:412` is a session and a line number in its transcript.")

    out += ["", "## Sessions, most friction first", ""]
    out.append("| session | days (UTC) | title | typed | interrupts | stop hook | permission | errors |")
    out.append("|---|---|---|---|---|---|---|---|")
    for session_id, s in ordered:
        s["title"] = s["title"] or (s["typed"][0][1] if s["typed"] else s["cwd"])
        out.append(f"| {session_id[:8]} | {when(s)} | {cell(s['title'], 60)} | {len(s['typed'])} | {len(s['interrupts'])} | {len(s['stop'])} | {len(s['permissions'])} | {len(s['errors'])} |")
    out.append("")
    for session_id, s in ordered:
        out.append(f"- {session_id[:8]}: {s['path'] or 'subagent transcripts only'}")

    out += ["", "## What Ashish typed", ""]
    for session_id, s in ordered:
        if not s["typed"]:
            continue
        out.append(f"### {session_id[:8]} {clip(s['title'], 70)}")
        for ref, text, after in s["typed"]:
            out.append(f"- {ref}{' [after interrupt]' if after else ''}: {clip(text, 260)}")
        out.append("")

    out += ["## Interrupts", ""]
    for _, s in ordered:
        for ref, (tool, detail) in s["interrupts"]:
            out.append(f"- {ref}: during {tool or 'no tool call'} {clip(detail, 160)}")

    out += ["", "## Stop hook feedback", ""]
    stops = [row for _, s in ordered for row in s["stop"]]
    for hook, rows in grouped(stops, lambda row: clip(row[1], 60)):
        out.append(f"### {len(rows)} x {hook}")
        for ref, _, reason in rows:
            out.append(f"- {ref}: {clip(reason, 420)}")
        out.append("")

    out += ["## Permission prompts and blocks", ""]
    out.append("| count | sessions | outcome | command | reasons | example |")
    out.append("|---|---|---|---|---|---|")
    permissions = [row for _, s in ordered for row in s["permissions"]]
    for (outcome, head), rows in grouped(permissions, lambda row: (row[1], command_head(row[2], row[3]))):
        reasons = ", ".join(sorted({row[4] for row in rows if row[4]}))
        out.append(f"| {len(rows)} | {session_count(rows)} | {outcome} | {cell(head, 40)} | {cell(reasons, 80)} | {rows[0][0]}: `{cell(rows[0][3], 140)}` |")

    out += ["", "## Tool errors", ""]
    out.append("| count | sessions | tool | error | examples |")
    out.append("|---|---|---|---|---|")
    errors = [row for _, s in ordered for row in s["errors"]]
    groups = grouped(errors, lambda row: (row[1], row[2]))
    for (tool, head), rows in groups:
        if len(rows) > 1:
            out.append(f"| {len(rows)} | {session_count(rows)} | {tool} | {cell(head, 60)} | {', '.join(row[0] for row in rows[:3])} |")
    out += ["", f"{sum(1 for _, rows in groups if len(rows) == 1)} more errors happened once each and are not listed."]
    return "\n".join(out) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--projects-dir", type=pathlib.Path, default=pathlib.Path.home() / ".claude" / "projects")
    parser.add_argument("--out", type=pathlib.Path, help="write the report here instead of printing it")
    args = parser.parse_args()
    sessions, skipped, cutoff = collect(args.projects_dir, args.days)
    report = render(sessions, skipped, cutoff, args.days)
    if args.out:
        args.out.write_text(report)
        print(f"{args.out}: {len(report.splitlines())} lines")
    else:
        sys.stdout.write(report)


if __name__ == "__main__":
    main()
