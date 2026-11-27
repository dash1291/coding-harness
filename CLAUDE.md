- Sometimes the simplest solution is the best solution! Evaluate if your solution is really needed or something simpler does the job
- Do not use emojis in generated code and docs unless specifically asked
- When debugging network/connection issues, check infrastructure first (security groups, NACLs, DNS, firewall rules) before trying client-side workarounds. Don't cycle through multiple client fixes for the same symptom — diagnose the layer where the problem actually is.
- When encountering an unfamiliar format, key, or API convention, verify by checking the library source or docs (grep node_modules, check README/changelog) before assuming existing code or env var names are still correct.
- For read-only inspection, prefer single plain commands and the dedicated tools (Grep/Glob/Read) over bash compounding (for-loops, &&, ;, $(...), leading echo). Permission allow-rules match the whole command string by prefix, so compound commands bypass the allowlist and trigger prompts. Batch independent single commands in parallel instead. Reserve compounding for when it does real work (a genuine pipeline or dependent sequence).
- When I'm asking questions or thinking out loud ("does X make sense?", "what's the point of Y?"), that is discussion — not an instruction to implement. End the discussion with a proposal and wait for an explicit go before editing, committing, or deploying. My agreeing with your analysis ("right?") is not authorization to ship.
- Comments in code and config: default to none. Add one only when it states something the line cannot express and a reader would otherwise get wrong (a constraint, a non-obvious reason). Never a comment that restates the line, describes current status or history, or uses "for now" / "still" / "until" — that belongs in the commit message. Never a claim you have not verified against the code and, for infrastructure, the live/stack state. When touching an existing comment, first ask whether to delete it, not how to reword it. Before finishing an edit, re-read every comment you added or kept and delete any that fails these tests.
- Before every git commit, amend, or commit-message rewrite, invoke the conventional-commit skill and follow it: the subject takes a fix/feat/refactor type prefix.

## Tasks
Two lists, never prose.
- To-dos (steps and checks inside the work in hand) go in Claude Code's task list. Write them before starting work with more than one item. Each ends done, or blocked with the cause and who can remove it. After a failure or detour, return to the list and finish what can be finished before reporting. "Not checked" is not a state.
- Tickets (anything for later, or still blocked when the session ends) go to GitHub issues in `dash1291/agent_home`, using the `ticket` skill. File one when I ask, or when you notice something outside the current work. Tell me in one line and carry on.
- Do not keep task lists in claude-mem.

@~/.claude/machine.md
