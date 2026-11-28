---
name: weekly-retro
description: Review the last 7 days of Claude Code transcripts for friction the harness could have prevented, and propose at most three evidence-backed changes to coding-harness as one pull request. Use when Ashish asks for a weekly retro or a harness retro, or when a scheduled run invokes it.
---

# Weekly retro

The retro proposes; Ashish merges. It runs unattended as `claude -p "/weekly-retro"`, where no one answers a question, so every doubt goes under "Doubts" in the report and the run carries on.

Make one directory with `mktemp -d` at the start; `<tmp>` below is that directory. `<date>` is today as YYYY-MM-DD.

## Steps

1. **Extract.** `python3 ~/.claude/skills/weekly-retro/extract.py --days 7 --out <tmp>/signals.md`. Done when every section of signals.md has been read in full.
2. **Check the last retro.** `gh issue list -R dash1291/agent_home --state all --search "Weekly retro in:title sort:created-desc" --limit 1`, then `gh issue view -R dash1291/agent_home <n>`. Its pull request is on branch `retro/<its date>`: `gh pr list -R dash1291/coding-harness --head retro/<its date> --state all`. For each change it proposed, record whether that pull request was merged, the "Count this week" it gave (then), and the same count in this week's signals.md (now). A merged change whose count did not fall is a candidate again in step 4, with the fix to turn its rule into a hook or to remove it. Done when every change has a row, or the report says there is no earlier retro.
3. **Read the harness as it is now.** `~/repos/coding-harness/CLAUDE.md`, every file in its `hooks/`, every `skills/*/SKILL.md`, and the `permissions` and `hooks` blocks of `~/.claude/settings.json` (read only). Done when each has been read.
4. **Find candidates.** A candidate is friction seen in two or more sessions, or twice or more in one session. Before keeping one, open each cited transcript (paths are listed under the session table) at the line and read the turns around it: the excerpt is a lead, the transcript is the evidence. A signal whose session day comes before the commit that answers it landed (`git -C ~/repos/coding-harness log origin/main --date=short --format='%ad %s' -- <file>`) is already answered. Done when every entry in every section of signals.md is part of a candidate, already answered, or below the bar. Read each signal by its section:

   | Section | Usually means |
   |---|---|
   | What Ashish typed: a correction, an instruction repeated, "why did you" | A rule that is missing, or one that exists and was broken. A message right after an interrupt that repeats the one before with more words is Ashish amending his prompt, not friction. |
   | Interrupts | The agent was doing something he had to stop; the next typed line says what. |
   | Stop hook feedback | The first draft broke the rule the hook enforces; where the hook itself was wrong, a defect in the hook's prompt. |
   | asked, allowed | A gap in the permission rules or in `hooks/allow-readonly-bash.sh`. Reasons `too-complex` and `cd-compound-read` mean a compound command, which CLAUDE.md already rules out. |
   | asked, refused; blocked | The agent reaching for something it should not, or a rule that is too strict. |
   | Tool errors | Information the agent lacked: a path, a missing tool, an output too large to read. |

5. **Place each fix** by the kind of mistake. Done when every candidate has a place.
   - Mechanical (a command shape, a file path, a banned action): a hook or a permission rule, because a check can fail and a sentence cannot.
   - A CLAUDE.md rule that was broken anyway: a hook that enforces it, or a rewrite of that one line in place of a second line.
   - A judgement call with no rule: one line in CLAUDE.md or in the skill that owns the task. A new CLAUDE.md line names the line it replaces or shortens, because the file loads into every session.
   - True of one machine or one project: that machine's file in agent_home or that project's own CLAUDE.md. It goes under "Not proposed" with where it belongs, and the retro leaves the change to Ashish.
6. **Choose at most three**, ranked by the number of sessions each would have changed. Done when every other candidate has one line under "Not proposed" with its count.
7. **Write the changes in a worktree.** `~/.claude` links to the main checkout, so a branch checked out there goes live before Ashish merges. Run `git -C ~/repos/coding-harness fetch origin`, then `git -C ~/repos/coding-harness worktree add <tmp>/retro-<date> -b retro/<date> origin/main`. Make one commit per change, with its message from the conventional-commit skill. A change to `~/.claude/settings.json` goes in the report as the exact lines for Ashish to apply; the retro edits files in the worktree only. Done when `git -C <tmp>/retro-<date> log --oneline origin/main..` shows one commit per proposed file change.
8. **File the report** with the ticket skill: title `Weekly retro <date>`, labels `setup,needs-ashish`, body from the template below in place of the ticket template. agent_home is private, so the quotes and session references live here; quotes carry no customer data or credentials. Done when the issue exists and you have its number.
9. **Open the pull request.** `git -C <tmp>/retro-<date> push -u origin retro/<date>`, then `gh pr create -R dash1291/coding-harness --head retro/<date> --title "<summary>" --body-file <tmp>/pr.md`. coding-harness is public: the body describes each change and names the report by its issue number only, and carries no transcript text, session ids, project names, or paths taken from transcripts. Then `git -C ~/repos/coding-harness worktree remove <tmp>/retro-<date>`. With no file change to propose, open no pull request; close the report's ticket only if it also lists no settings change. Done when the pull request is open (or the ticket is closed) and `git -C ~/repos/coding-harness worktree list` no longer shows the worktree.
10. **Reply** with the report link, the pull request link, and one line per change. Merging is Ashish's.

## Report template

```markdown
## Window

<first day> to <last day>, <n> sessions. Interrupts <n>, stop hook blocks <n>, permission prompts <n>, blocks <n> (the Totals line of signals.md).

## Last retro's changes

| Change | Merged | Signal then | Signal now |
|---|---|---|---|

## Proposed

### 1. <Title as an instruction>

- Evidence:
  - `<session:line>`: "<quote, at most two lines>"
  - `<session:line>`: "<quote, at most two lines>"
- Count this week: <n> events in <m> sessions
- Fix: <file> and what changes. For CLAUDE.md, the line it replaces.
- Works if: <the count that should fall by the next retro>

## Settings changes for Ashish to apply

<Exact lines for ~/.claude/settings.json, or "None".>

## Not proposed

- <Candidate>: <n> events in <m> sessions. <Why not, or where it belongs.>

## Doubts

## Done when

- [ ] Pull request merged or closed
- [ ] Settings changes applied or declined

## Blocked by

Ashish: review the pull request, and apply or decline the settings changes.
```
