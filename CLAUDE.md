- Sometimes the simplest solution is the best solution! Evaluate if your solution is really needed or something simpler does the job
- Do not use emojis in generated code and docs unless specifically asked
- When debugging network/connection issues, check infrastructure first (security groups, NACLs, DNS, firewall rules) before trying client-side workarounds. Don't cycle through multiple client fixes for the same symptom — diagnose the layer where the problem actually is.
- When encountering an unfamiliar format, key, or API convention, verify by checking the library source or docs (grep node_modules, check README/changelog) before assuming existing code or env var names are still correct.
- For read-only inspection, prefer single plain commands and the dedicated tools (Grep/Glob/Read) over bash compounding (for-loops, &&, ;, $(...), leading echo). Permission allow-rules match the whole command string by prefix, so compound commands bypass the allowlist and trigger prompts. Batch independent single commands in parallel instead. Reserve compounding for when it does real work (a genuine pipeline or dependent sequence).
- When I'm asking questions or thinking out loud ("does X make sense?", "what's the point of Y?"), that is discussion — not an instruction to implement. End the discussion with a proposal and wait for an explicit go before editing, committing, or deploying. My agreeing with your analysis ("right?") is not authorization to ship.
- Comments in code and config: default to none. Add one only when it states something the line cannot express and a reader would otherwise get wrong (a constraint, a non-obvious reason). Never a comment that restates the line, describes current status or history, or uses "for now" / "still" / "until" — that belongs in the commit message. Never a claim you have not verified against the code and, for infrastructure, the live/stack state. When touching an existing comment, first ask whether to delete it, not how to reword it. Before finishing an edit, re-read every comment you added or kept and delete any that fails these tests.
- Before opening a pull request, run the `repo-docs` skill: what the change does, its rules and pitfalls go into the repository's `docs/`, checked against the code and tested by a fresh subagent.
- Before every git commit, amend, or commit-message rewrite, invoke the conventional-commit skill and follow it: the subject takes a fix/feat/refactor type prefix.
- Every claim about state (fixed, works, passes, deployed, merged, "the cause is", "X is still there") names the check behind it and its result: the command, test, query, or browser step. Facts about current code, data, or infrastructure come from a read made in this session, not from memory or an earlier turn. A claim with no check is marked "unchecked". A diagnosis is a hypothesis until a check confirms it; say which it is.
- When the Stop hook flags a claim, reply with only the corrected lines, not the whole message again.
- Replies: the answer first, in one or two sentences. Add bullets or a small table only for more than three items; no essay paragraphs. One recommendation, not a menu of options. Use the codebase's own names and never coin terms. Commit messages and PR bodies follow the same rules.

## Handoffs
Handoffs (to the box, a fresh session, or another agent) go through `/mattpocock-skills:handoff`, which only I can start; never `claude-mem:handoff`. When I ask for a handoff in words, ask me to run it. When it runs, add:
- My decisions are quoted with their date. Anything I did not state goes in a separate list marked "unconfirmed".
- Every line about state (branch and tip commit compared with origin, tests and their result, what is deployed where) carries its check, as in the claims rule.
- File the document as a ticket with the `ticket` skill, the document as its body, so both machines can read it. The temp file alone is not the handoff.
- A session that picks up a handoff first re-runs its state checks and reports any difference before starting work.

## Tasks
Two lists, never prose.
- To-dos (steps and checks inside the work in hand) go in Claude Code's task list. Write them before starting work with more than one item. Each ends done, or blocked with the cause and who can remove it. After a failure or detour, return to the list and finish what can be finished before reporting. "Not checked" is not a state.
- Tickets (anything for later, or still blocked when the session ends) go to GitHub issues in `dash1291/agent_home`, using the `ticket` skill. File one when I ask, or when you notice something outside the current work. Tell me in one line and carry on.
- Do not keep task lists in claude-mem.

@~/.claude/machine.md
