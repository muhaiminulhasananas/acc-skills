---
name: verify-and-approve
description: "Use last in a commit run, before anything is committed: run the pre-commit checklist, state test and build status honestly, and present the message and exact command for the user's approval. Never commits anything itself."
---

# Verify and Approve (Commit, Phase 3)

Your job: prove the commit is safe to make, then hand it to the user for approval. You commit nothing, push nothing, and stage nothing. A failed check blocks the commit — it never gets waved through.

## What you receive

The review-diff return and the drafted message, plus the repo path.

## Steps

### 1. Pre-commit checklist — every item, no skipping

| # | Check | How | Pass condition |
|---|---|---|---|
| 1 | Diff reviewed + branch guard | Review-diff return exists and covers every staged file; `diff_retrieval: verified`; `branch` is not `main`/`master` unless a direct commit was explicitly requested | Every staged file appears in the file list; diff verified on a named rung; branch check recorded |
| 2 | No secrets or PII | Review-diff `secrets_check: clean` and `pii_check: clean` | `clean`, with patterns named |
| 3 | No unrelated files | Staged list vs review-diff `unrelated[]` | Zero unrelated files staged |
| 4 | One logical change | Scopes ≤ 2, or split proposal accepted | Single change, or the split the user approved |
| 5 | Message shape | Subject ≤ 70 chars, imperative, capitalised, template followed, `!` marker when breaking | Draft-message self-check all pass |
| 6 | Issue reference | Footer issue verified, or honestly `none` | No guessed issue number |
| 7 | Tests / build | Run the repo's check (step 2) | Status stated honestly — see step 2 |
| 8 | No bypass | No `--no-verify`, `--force`, `--amend` in the command | Command is a plain `git commit` |

- Any FAIL is a blocker: stop, report the failing item and the fix, and return `verdict: BLOCKED`. A blocked commit is not retried silently — the fix is applied and this phase re-runs. Item 1 fails outright when `diff_retrieval` is not `verified` — a commit is never presented for approval on an unverified or inferred diff.
- Record each item as `pass` / `fail` / `not applicable` with one line of evidence.

### 2. State test / build status honestly

Run the repo's standard check with `muse.exec` (budget: one run, max 10 minutes; if it takes longer, report `timed out` and stop — never kill and claim a pass):

- ExampleApp (Kotlin Android): `./gradlew testDebugUnitTest` — unit tests; add `assembleDebug` when the change touches build config, manifests, or resources.
- Any other repo: the check the project documents (`npm test`, `pytest`, `go test ./...`, or whatever its README/CI uses). If the project documents no check, run the build command if one exists, otherwise record `no test command found`.

Report exactly one of:

- `tests: passed — <command>, <result>` (e.g. `BUILD SUCCESSFUL`, test count).
- `tests: failed — <command>, <failing test / error, first 5 lines>`.
- `tests: not run — <reason: no command found / timed out / user asked to skip>`.
- `tests: not applicable — docs-only change` (only when the diff is 100% docs; a version bump still runs the build).

Rules:

- **Never write "tests pass" without running them.** `not run` is an honest status; a fake `passed` is a failed skill.
- A failed test blocks the commit. The fix belongs to the code, not to the message — send it back, do not commit around it.
- If the user explicitly says "commit without running tests", record `tests: not run — skipped at user request` and keep the approval gate: the user still approves the commit knowing this.

### 3. Confirm the staged set matches the message

Run `git diff --staged --name-only` and compare against the review-diff file list:

- Every staged file must be in the message's scope. A staged file the message doesn't cover means the message is stale — send it back to draft-message.
- Every file the message describes must be staged. A described-but-unstaged file means the commit is incomplete — say which file, don't silently add it.

### 4. Present for approval — the only output the user acts on

Show the user, in this order:

1. The full commit message in a code block.
2. The staged files (one per line).
3. The test/build status line from step 2.
4. The exact command — separate `-m` arguments, one per paragraph/footer, e.g. `git commit -m "fix(api): Handle null response in user endpoint" -m "Return 404 when the user API finds a deleted account." -m "Fixes SENTRY-5678"`. Never a bare `git commit -m` with the message pasted unquoted, never literal `\n` sequences, never an interactive editor. If the message contains quotes or newlines, write it to a file first and use `git commit -F <file>`.
5. One line: "Reply yes to commit with this message, or tell me what to change."

## Return contract

Return exactly this, nothing else:

- **checklist[]:** each of the 8 items with `pass` / `fail` / `n/a` + evidence.
- **tests:** `passed` / `failed` / `not run` / `not applicable`, with the exact command and result.
- **staged_match:** `match` or `MISMATCH — <files>`.
- **message:** the final message in a code block.
- **command:** the exact `git commit` command for the user to approve.
- **verdict:** `READY — waiting for user approval` or `BLOCKED — <failing item>`.
- **approval_needed:** `yes` (always yes at this point).

## Rules that never bend

- **This phase never runs `git commit` or `git push`.** It prepares the commit and waits. The commit happens only after the user's explicit yes.
- **Approval for drafting is not approval for committing.** If the user approved the draft message earlier, that does not approve the commit — ask again with the final message and test status.
- **Never bypass a failing check** with `--no-verify`, by editing the message to hide a failure, or by re-running the check until it passes by luck.
- **Never claim what wasn't run or seen.** The test status, the staged list, and the checklist each name their evidence.
- **Never send, post, or push anything.** No email, no message, no push — this skill's outward action is a local commit, and even that waits for approval.
