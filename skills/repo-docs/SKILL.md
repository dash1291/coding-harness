---
name: repo-docs
description: Write or update the repository's docs/ page for a change, check it against the code, and have a fresh subagent test it. Use before opening a pull request, or when asked to document part of a repository.
---

# Repo docs

A page in `docs/` is for the person or agent who changes this area next and was not in the session. The code shows what happens; the page carries what the code cannot: the rules, the reasons behind them, and the traps. The session that made the change is the only place those reasons exist, so the page is written before the session ends.

## 1. Decide

A page is needed when the change brings in or alters any of:

- a rule that spans files, which a reader of any one file would get wrong;
- a decision with a reason, taken in the session or a review;
- a pitfall the session hit or found.

A fix that restores the documented behaviour, a refactor, or a dependency bump needs no page. Otherwise find the page that covers the area (`ls docs/`, then grep for the area's main names) and update it; start a new page only when none covers it.

Done when you can name the page to change, or say in one sentence why none is needed. If none is needed, go to step 6.

## 2. Gather

List, from the session, the review documents and the user's messages:

- each decision, with its date and its reason in the user's words;
- each rule the change enforces, and where in the code it lives;
- each mistake made or nearly made during the work.

Done when every decision taken in the session is on the list. A decision the user did not state is left out, not guessed.

## 3. Write

Use these sections, leaving out any that would be empty:

- **Where it is defined:** a table of each concept and the file and name that hold it.
- **The rules:** what holds and why, each decision with its date.
- **Pitfalls:** each as the trap, then what to do instead.
- **How to extend it:** the steps for the most likely next change, naming the pull request that last did it.

Write the current state only. History belongs in commit messages, status in tickets. Name things as the code names them. Prefer pointing at a file over restating it; restate only what a reader could not find by looking.

Done when every item from step 2 is in the page or knowingly dropped.

## 4. Check against the code

For every file, function, constant, count, and quoted string in the page, grep it on the branch being merged and read the line that matches. A count is recounted, not remembered.

Done when every reference has been matched to a line on the branch. Fix each miss in the page, not in your memory of the code.

## 5. Test with a fresh subagent

Spawn a subagent with only the repository path, the page's path, and a task the page claims to support, the most likely next change in this area (for a page on supported currencies: "list every edit needed to add a new currency"). A task exercises only the sections it needs, so each section a reader acts on gets its own task and its own subagent (for the same page: "make one currency round like another", which tests the rounding rules). Do not tell it what the page says, what you changed, or what you expect it to find. Ask it to:

1. do the task from the page first, then check its answer against the code;
2. report each place the page was wrong against the code, was missing something the task needed, or misled it, with the file and line that shows it.

Fix what it reports. Run a new subagent after a fix that changed a rule or a step.

Done when a run reports nothing wrong against the code, and every gap it names is fixed or deliberately out of the page's scope.

## 6. Point and report

If agents must read the page before changing that area, add one line to the repository's `AGENTS.md`: the page, then the changes that should send an agent to it. Keep it to one line; `AGENTS.md` is loaded on every turn.

In the pull request body, add a `## Docs` section after Evidence: the page changed and the subagent's result, or the one sentence from step 1 on why no page was needed.
