---
name: conventional-commit
description: Write git commit messages in Conventional Commits form, with a fix/feat/refactor type prefix on the subject. Use before every git commit, amend, or squash, and when asked to rewrite a commit message.
---

# Conventional commit messages

Every commit subject has the form:

```
<type>(<scope>)?: <summary>
```

The scope is optional. The summary is imperative, lowercase, without a trailing period, and the whole subject stays under 72 characters.

## Choosing the type

Pick the type from what the change does to the codebase, not from what prompted it.

| Type | Use when the change |
|---|---|
| fix | corrects wrong behaviour, including the tests that prove the fix |
| feat | adds something a user or operator can see or use |
| refactor | restructures code with no behaviour change |
| perf | changes behaviour only to make it faster or cheaper |
| test | adds or changes tests without touching production code |
| docs | changes documentation, comments, or AGENTS.md style guidance |
| chore | changes tooling, dependencies, hooks, or config with no product effect |
| ci | changes CI workflows |
| build | changes the build system or build scripts |
| revert | reverts an earlier commit; name it in the body |

When a commit mixes types, split it. If it cannot be split, the type is the one a reader would be most surprised to miss: fix over refactor, feat over chore.

A breaking change adds `!` after the type or scope, such as `feat!:`, and a `BREAKING CHANGE:` paragraph in the footer saying what breaks and what to do.

## Scope

Add a scope only when the repository already uses them or the change is confined to one clear area, such as `fix(worker):`. Leave it out otherwise.

## Body

Keep the body as it would be written without the prefix: the reason the change exists, the mechanism in one or two paragraphs, and how it was verified. Wrap at 72 characters. Do not restate the diff. Name a bug by its symptom, not by a ticket alone.

End with any attribution trailers the session requires, each on its own line after a blank line.

## Examples

```
fix: serialize writes to one content item with an advisory lock

Payload rewrites every locale row on a single-locale update, so parallel
run items for one product erased each other's markets. upsertContentItem
now takes pg_advisory_xact_lock on (sku, contentType, brand) inside one
transaction. Two new pipeline tests race items on create and on update.
```

```
feat: add a cancel button to runs, and resume after a cancel
```

```
refactor: move cancel and resume bookkeeping out of the request into the worker
```

```
chore: run the production build in a pre-push hook
```

## Before committing

1. Read the staged diff and name what it does in one sentence.
2. Choose the type from the table. If two fit, split the commit.
3. Write the subject, then check it reads as "this commit will <subject>".
4. Write the body with reason, mechanism, and verification.
