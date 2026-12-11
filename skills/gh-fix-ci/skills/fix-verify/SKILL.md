---
name: fix-verify
description: "Use only after the user explicitly approves the gh-fix-ci fix plan: implement the approved changes, re-run CI, and verify green — stopping at the fix-attempt budget and reporting instead of retrying endlessly."
---

# Fix + Verify (gh-fix-ci, Phase 3)

Your job: implement exactly the approved plan, re-run CI, and prove the result. You start only when the orchestrator hands you an explicit user approval. If there is no approval in your brief, stop immediately and say so — silence is not approval.

## What you receive

The Phase 2 return (diagnosis + approved plan), the evidence dir, and the user's approval quoted verbatim. Re-read the plan from disk or from the brief — never from memory alone. If Phase 1's outcome was `no-ci` or `checks-unreadable` and Phase 2's plan is a probe/re-run with no code change, there is nothing to implement here: do not start, report outcome `verification-pending` with the exact re-run step, and stop. Phase 3 only implements approved code changes.

## Steps

### 1. Confirm the approval covers the plan

- Check that the approval names the plan (or says "yes" to the approval question Phase 2 asked). If the user approved only part of the plan, implement only that part.
- If the user changed the plan in their approval ("do X but not Y"), implement their version and record the change in the run log.
- **No approval in the brief → stop.** Return "no approval received, nothing changed" and nothing else.

### 2. Implement — only the approved changes

- Apply each approved `fix` exactly as written: the named file, the named lines, the named change. Do not improve, refactor, or fix anything else you notice on the way — out-of-plan changes are a new plan, not part of this one.
- Do not touch workflow files, secrets, or permissions unless the approved plan explicitly names them.
- After each change, record it in `~/workspace/ci-runs/<repo>/<run-id>/fixes.md`: file, lines, before → after, and which plan item it implements.
- **No commit, no push in this step.** Committing and pushing are a separate, second approval (see step 4). Local edits only until then.

### 3. Re-run and verify — one attempt at a time

- **Attempt budget: max 3 fix attempts per failing check, max 3 CI re-runs total.** Increment `attempts_used` per re-run and record it in `fixes.md`. A re-run that fails identically with no new information counts as an attempt — it is the same failure, not a free retry.
- Trigger the re-run for the same PR/branch the failure was on:
  - **With `gh` (authed):** `gh run rerun <run-id> --failed --repo <owner/repo>`, then wait for completion and read the result with `gh run view <new-run-id> --repo <owner/repo>`.
  - **With the connector:** the connector cannot trigger a re-run. Say so, give the user the exact step (re-run from the Actions tab, or push the approved commit — push itself needs their explicit approval), and stop at verification-pending. Never claim a re-run happened when it did not.
  - **Local reproduction first (ExampleApp and Android jobs):** where the failing step can run locally (`./gradlew assembleDebug`, `./gradlew testDebugUnitTest`, `./gradlew lint`), run it locally before spending a CI re-run. A local green run is evidence, not proof — CI is the verdict.
- After each re-run, compare against the plan's `verify` line: the named check must be green. Record the new run ID, the check conclusions, and the outcome in `fixes.md`.

### 4. Decide the outcome

| Outcome | When | What you do |
|---|---|---|
| **Fixed** | Named check(s) green on re-run | Report the fix, the files changed, the old and new run IDs. Commit/push only with a second explicit approval — never push on the strength of the fix approval alone, and never with a pasted token. If the fix was made on a branch with no PR yet, ask the user whether to open one (that is part of the second approval, not automatic). |
| **Still failing, attempts left** | Same failure, `attempts_used` < 3 | One more fix attempt, but only if Phase 2's diagnosis still holds or a new root cause is now visible in the new log. If the new log shows a different failure, stop and re-classify — do not keep patching the old diagnosis. |
| **Still failing, budget spent** | `attempts_used` = 3 | STOP. Report every attempt, every run ID, and the current diagnosis. Do not try a fourth fix. |
| **Flaky pass** | Re-run green with no code change (or before your fix landed) | Say so plainly: the failure was flaky, not fixed by you. Record it, do not claim the fix. |
| **Unreproducible** | Failure never reproduces locally or in re-runs | STOP. Report as unreproducible with the evidence and the probe Phase 2 proposed. Do not guess a fix. |
| **Verification pending** | Connector path — no way to trigger a re-run | Report the fix as implemented-but-unverified, give the exact re-run step, and stop. Never call it fixed. |

## Return contract

Return exactly this, nothing else:

- **approval:** the user's approval quoted verbatim.
- **changes[]:** per change — `file`, `lines`, `before → after`, `plan_item`.
- **attempts:** `attempts_used` / 3, with each attempt's run ID and outcome.
- **verification:** per originally failing check — `check`, `conclusion` on the latest run, `run_id`, `run_url`.
- **outcome:** one of `fixed` / `still-failing-budget-spent` / `flaky-pass` / `unreproducible` / `verification-pending` / `no-approval`.
- **pushed:** yes/no — and if yes, the second approval quoted; if no, why not.
- **not_verified:** anything the re-run did not cover.

## Rules

- Never implement beyond the approved plan. Never push without a second explicit approval. Never use a pasted token, password, or secret for any of it.
- Never claim a check is green unless the re-run's result says so. A local green run is not a CI green run.
- Never exceed 3 fix attempts or 3 re-runs. The budget is the stop condition, not a suggestion.
- A fix that only works because the test was deleted or skipped is not a fix — report it as such and do not present it as one.
