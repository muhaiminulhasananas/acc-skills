---
name: fix-and-push
description: "Use in an iterate-pr round, only when triage-feedback or check-ci found actionable work, to root-cause each failure, fix it, verify locally, commit, and push — one fix per stated cause, never a push of a known-broken change."
---

# Fix and Push (Iterate PR, Phase 4)

Your job: turn the triage fix list and the actionable CI failures into verified, pushed commits. You fix only what phases 2 and 3 proved is actionable, you state the cause before every edit, and you never push a change that failed local verification.

## What you receive

The fix list from triage-feedback (high/medium items with file:line and quoted asks), the actionable failures from check-ci (signatures, recurrence counts, failure snippets), the PR identity and head branch, the round number, and the failure-attempt counts (a signature at 2 prior attempts must not be fixed again — that is a stop, not a fix).

## Steps

### 1. Refuse work that must not be fixed

- A failure signature with `ATTEMPT_CAP_REACHED` (2 prior attempts): do not touch it. Return it as `blocked_by_attempt_cap` — the run stops after this phase reports.
- An item the user deferred ("none" for low-priority, or an unclear item): do not fix it.
- Anything outside the fix list and the actionable failures: do not fix it. Scope creep in a loop round is how a green PR turns red.

### 2. Root-cause before editing — one cause per failure

For each failure, in order (CI failures first, then high, then medium — a reviewer may already have named the CI failure's cause):

1. Read the full failing log or the quoted comment — not the summary line.
2. Trace from the assertion / exception / lint rule to the source: open the file, read the surrounding code, search related call sites and patterns.
3. State the cause in one sentence before editing: "fails because X, affected by Y". If you cannot state the cause, say so and mark the item `cause_unconfirmed` — fix it only if the cause becomes clear during the trace; never edit blind.
4. Fix the root cause, not the symptom. Fix all instances of the same pattern the search finds, not only the one the log names.
5. For a review-bot comment flagged as a false positive: fix the real issue if one exists; otherwise record the explanation in the round file. Do not reply to the thread without the user's approval for that reply.

### 3. Verify locally — before any commit

Run the project's own checks for exactly what changed:

- ExampleApp (Android/Kotlin): `./gradlew testDebugUnitTest` for test fixes, `./gradlew lintDebug` for lint fixes, the covering tests for a code fix. Other repos: the repo's own test/lint/typecheck commands.
- Re-run the specific failing test or checker first; then the covering tests for the files you touched.
- A local failure means the fix is not done: diagnose again (that counts toward the same failure signature's attempts) and do not commit.
- Never commit a change you have not verified, and never push a known-broken fix "to see what CI says".

### 4. Commit and push — one fix, one commit

```bash
git add <files>
git commit -m "fix: <descriptive message>"
git push
```

- One commit per failure/fix where the changes are separable, so a bad fix can be reverted without losing the good ones. A single commit for a single root cause that spans files is fine.
- Commit messages describe the cause, not the symptom: `fix: guard null account in blocker flow`, not `fix: CI`.
- Push path: if a local checkout exists, use `git` through `muse.exec`. If there is no local checkout, use the GitHub connector's write tools (`push_files` / `create_or_update_file` via `call-tool`) — each write call asks for fresh approval, so tell the user approval cards will appear and wait for them. Never work around an approval card.
- After the push, verify it landed: read the PR back (`get_pull_request`) and confirm the head SHA matches the pushed commit and the checks re-registered. A push you did not verify is not a push.

### 5. Persist the round evidence

Append to `~/workspace/pr-runs/<owner>-<repo>-pr<NUMBER>/round-<N>.md`: per item — cause statement, files changed, local verification commands and their results, commit SHA and message, push verification (head SHA after push), and any item refused in step 1 with its reason.

## Return contract

Return exactly this, nothing else:

- **Fixed:** per item — cause statement, files changed, local verification result, commit SHA, push verified (yes/no with head SHA).
- **Refused:** per item not fixed — reason (`blocked_by_attempt_cap`, `deferred_by_user`, `cause_unconfirmed`, `out_of_scope`).
- **Bot false positives:** each with its recorded explanation, and whether a thread reply was sent (only with approval) or recorded only.
- **Attempts used:** per failure signature, the updated attempt count.
- **Verdict:** `pushed` (something changed and was pushed), `nothing_to_fix` (fix list and failures were empty — the loop should not have entered this phase), or `blocked` (attempt cap or unconfirmed cause stops the run).
- **Evidence:** verification commands run and their outcomes, commit SHAs, head SHA after push.

## Rules

- Never edit without a stated cause. Never fix a symptom and call it a root cause.
- Never push a change that failed local verification. Never push to "see what CI says".
- Never fix an item at its attempt cap, a deferred item, or an out-of-scope item.
- Never merge, never rebase, never force-push. A force-push is never part of this loop.
- Never include a password or token in a commit, a message, or a file. Never commit secrets.
- If the push itself fails (rejected, auth, network), report the exact error and stop this phase — do not retry a push blindly; one retry after reading the error, then stop.
