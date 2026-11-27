---
name: ticket
description: File, pick up, or update a ticket (work for later) as a GitHub issue in dash1291/agent_home. Use when Ashish asks for a ticket, when you notice something outside the work in hand, or when a to-do is still blocked at the end of a session.
---

# Ticket

Tickets are GitHub issues in the private repo `dash1291/agent_home`. A ticket holds work for later. Steps and checks inside the work in hand are to-dos and stay in the session's task list, not here.

Pass `-R dash1291/agent_home` on every command, directly after the subcommand: sessions run in other repos, and the permission rules that let these commands run without a prompt match on that prefix.

## File a ticket

1. Look for an existing one: `gh issue list -R dash1291/agent_home --state open --search "<key words>"`. If a ticket already covers it, comment on that ticket instead of filing a new one.
2. Write the body to a file with the Write tool, using the template below.
3. `gh issue create -R dash1291/agent_home --title "<title>" --label "<project>,<state>" --body-file <path>`
4. Tell Ashish in one line, with the title and the link, and carry on with the work in hand.

The reader is a fresh session with none of this conversation, or Ashish a week from now. Write for them.

- **Title:** the outcome, as an instruction. "Fix Sign out link doing nothing in the header", not "Sign out issue".
- **No credentials, connection strings, or customer data**, even though the repo is private.

```markdown
## What and why

<What is wrong or wanted, and why it matters. Two to five sentences.>

## Where

<Repo, branch, pull request, and the state as of <date>. Name a file only when the ticket is about that exact place.>

## Done when

- [ ] <A result someone can check, not an activity>
- [ ] <...>

## Blocked by

<Only if blocked: the cause, and who can remove it. Leave the section out otherwise.>
```

## Labels

Every ticket carries exactly one state label and one project label.

- **State:** `ready-for-agent` when an agent can do it without asking; `needs-ashish` when it waits on his decision, his go, or access only he has. A `needs-ashish` ticket has a "Blocked by" section that says what he is being asked.
- **Project:** `content-generation`, `maitred`, `fluidapp`, `foliotracker`, or `setup` for the agent harness itself. For a project with no label yet, create one named after its repo with `gh label create <name> -R dash1291/agent_home --color 1D76DB --description "Project: <repo>"`.

## Pick up a ticket

1. `gh issue view -R dash1291/agent_home <n> --comments`
2. Turn its "Done when" lines into to-dos in the session's task list and work from there.
3. Record progress as comments: `gh issue comment -R dash1291/agent_home <n> --body-file <path>`. Do not rewrite the body; Ashish may be editing it.

## Finish or hand back

- **Done:** every "Done when" line is true. Close with a comment that gives the result for each line and where the work is (commit, pull request, file): `gh issue close -R dash1291/agent_home <n> --comment "<summary>"`.
- **Stopped before done:** comment what is finished, what is left, and what blocks it. If it now waits on Ashish: `gh issue edit -R dash1291/agent_home <n> --add-label needs-ashish --remove-label ready-for-agent`.

## If GitHub does not answer

Retry once. If it still fails, carry on with the work in hand and put the full ticket text in your report to Ashish, saying it was not filed.
