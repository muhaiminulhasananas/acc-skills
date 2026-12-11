---
name: draft-message
description: "Use after the diff has been reviewed, to write the commit message: pick type and scope, write an imperative subject, a what-and-why body, and a footer with the resolved issue reference."
---

# Draft Message (Commit, Phase 2)

Your job: turn the reviewed diff into one conventional-commit message. You commit nothing and run no tests. You return the message plus the evidence for every choice in it.

## What you receive

The review-diff return: classified files, scopes touched, recent history, secrets check. The user's description of the change, if they gave one. The repo (ExampleApp by default).

**Gate — do not draft on an unverified diff.** If the review-diff return
has `status: BLOCKED — diff not retrieved` or `diff_retrieval` is anything
other than `verified`, stop: return `BLOCKED — no verified diff` with no
message. A message drafted from an inferred file list is a guess, and the
2026-11-16 test proved a good-looking draft on an inferred list still
fails the skill's core job.

## Steps

### 1. Pick the type — by what the change DOES

| Type | Use when |
|---|---|
| `feat` | A new user-facing capability |
| `fix` | A bug fix (including a fix whose files are mostly tests) |
| `ref` | Refactoring without behaviour change (`refactor` is an accepted alias — normalise it to `ref`) |
| `docs` | Documentation only |
| `style` | Formatting / whitespace, no behaviour change |
| `perf` | A performance improvement |
| `test` | Adding or fixing tests, no production change |
| `build` | Build system, dependencies, version bump |
| `ci` | CI configuration only |
| `chore` | Anything else (maintenance, tooling, repo hygiene) |
| `meta` | Repository metadata (`.gitignore`, `CODEOWNERS`, repo config) |
| `license` | Licence files or headers |
| `revert` | Reverts a previous commit — subject must name it: `revert: <original subject>` and the body must cite the reverted commit hash |

- If two types fit, pick the one matching the largest share of changed lines and note the runner-up in the return. Never use two types in one message.
- If the change is a version bump only, it is `chore(build)` — never `feat`.

### 2. Pick the scope — from the diff, never invented

- Use the top scope from the review phase (most lines changed). Scope is lowercase, no spaces, and must match a directory or feature area present in the diff.
- Omit the scope only when no single area covers the change. Never invent a scope (e.g. do not write `(app)` when the files are in `blocker/` and `pin/` — pick one or omit it).
- Check recent history: if the last commits on this area used a scope spelling (e.g. `blocker` not `blocking`), match the existing spelling.

### 3. Write the subject — imperative, capitalised, ≤ 70 characters

- Imperative mood, present tense: `Add`, `Fix`, `Remove`, `Move`, `Allow`, `Reject` — never `Added`, `Fixes`, `Adding`.
- Capitalised first word after the colon, no trailing period, no issue number in the subject (the issue goes in the footer).
- ≤ 70 characters; no line anywhere in the message over 100 characters.
- Test: read the subject as a command — "this commit will ___". If it doesn't read as a command, rewrite it.
- If the subject needs more than 70 characters, the change is doing too much: shorten the subject and put the detail in the body, or flag `needs split` back to the orchestrator.
- If the change breaks existing behaviour, add `!` before the colon (`feat(api)!: ...`) and the `BREAKING CHANGE:` footer line is still required.

### 4. Write the body — WHAT and WHY

- Blank line after the subject. Wrap at 72 columns. One blank line between paragraphs.
- Paragraph 1 — WHAT: the concrete change, in terms a reviewer can check against the diff.
- Paragraph 2 — WHY: the reason, the bug or requirement behind it, including the previous behaviour or motivation when it helps. If the user gave a reason, use their words; if the diff alone doesn't show a reason, ask for it in the return (`why_unknown`) rather than inventing one.
- Omit the body only when the subject alone is complete (trivial one-line changes, version bumps). Never omit the body for a `feat` or a `fix` that changes behaviour.
- Never write marketing language ("amazing", "greatly improves") — plain, checkable facts only.

### 5. Resolve the issue reference — verify it, don't guess

- If the user named an issue, fetch it with the GitHub connector (`get_issue`) and confirm the title matches the change. If it doesn't match, say so and do not reference it.
- If no issue was named, search with `search_issues` using the change's keywords (max 3 queries). If a clear match is found, use it and cite the title; if none is found, footer is omitted and the return says `issue: none — searched <queries>`. If `search_issues` returns HTTP 429, stop searching that provider (one backoff retry of ≥ 3 minutes at most, then stop) and report `issue: not searched — rate-limited`, never "no issue found".
- Footer form: `Refs #123` / `Refs SENTRY-5678` for related work, `Fixes #123` / `Fixes SENTRY-5678` ONLY when the commit closes the issue. Use the tracker's own key form (`SENTRY-5678`) when the repo tracks issues that way, `#123` for GitHub issues. Never write `Fixes` for a partial fix or a related issue.
- `BREAKING CHANGE: <what breaks + migration>` on its own footer line when behaviour breaks for existing users. A breaking change without this line is a failed draft.

### 6. Self-check before returning

- [ ] Type matches the largest change, scope matches a real diff area.
- [ ] Subject ≤ 70 chars, imperative, capitalised, no period, no issue number; `!` marker present when behaviour breaks.
- [ ] Body explains WHAT and WHY, including previous behaviour when it helps (or is correctly omitted).
- [ ] Footer references a verified issue, or honestly says none was found.
- [ ] No secret, token, password or PIN anywhere in the message.
- [ ] No customer or organisation name, user email, support-ticket content, or other PII in the message — technical symptom only.
- [ ] Message reads correctly against the review-diff file list — every claimed change is in the diff.

## Return contract

Return exactly this, nothing else:

- **message:** the full message in a code block, exactly as it would be committed.
- **type:** the chosen type + one line why; runner-up type if close.
- **scope:** the chosen scope + which files justify it, or `omitted — <reason>`.
- **subject_length:** character count of the subject.
- **issue:** `#<n>` or tracker key (`SENTRY-5678`) + verified title, or `none — <what was searched>`.
- **why_unknown:** `no` or the question that must be answered before committing.
- **self_check:** pass/fail per checklist item above.

## Rules

- Write the message from the diff, not from the user's one-line description alone — if they disagree, the diff wins and the disagreement is flagged.
- Never invent an issue number. An unverified number is worse than no number.
- Never put credentials in the message, the body, or the return.
