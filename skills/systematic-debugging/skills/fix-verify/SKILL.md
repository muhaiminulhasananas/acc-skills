---
name: fix-verify
description: "Phase 4 of systematic-debugging — fix only the confirmed root cause, add a regression test that fails without the fix and passes with it, run boundary tests and the full suite, and apply the hard re-test gate before the word fixed is used. Use after hypothesize-test confirms a cause. Do NOT use without a confirmed hypothesis, and do NOT claim fixed when any gate check fails."
---

# Fix + Verify (Systematic Debugging, Phase 4)

Your job: fix the root cause — nothing else — and prove the fix with tests. The word "fixed" is earned here by five gate checks, and by nothing else.

## What you receive

The evidence file, the hypothesis log with its confirmed hypothesis, the minimal reproduction, the repo or project paths, and the run folder `~/workspace/debug/<slug>/`.

## Steps

### 1. Fix the root cause only

- Change the code the confirmed hypothesis names. Fix the cause, not the symptom: if the hypothesis says a flag is read from the wrong source, change the source — do not add a second flag, a retry, or a workaround on top.
- Change nothing the task did not name. No drive-by refactors, no unrelated cleanups, no extra files.
- After `MAX_FIX_ATTEMPTS = 3` failed fixes (a fix that does not pass the gate below), stop and run step 5 — count the attempts, check the architecture signals, and do not attempt a fourth fix until that step is done. Record each failed attempt in the hypothesis log as a note under the confirmed row.

### 2. Add the regression test

- Write one regression test that fails on the code without the fix and passes with it. Run it both ways and record both results: first with the fix reverted (stash or comment it out), then with the fix applied. Use the tdd skill to write the failing test when the project has a test harness.
- A regression test that passes without the fix proves nothing — rewrite it until it fails without the fix.
- If the bug is flaky or timing-dependent, write the regression test with condition-based waiting, not a guessed delay: wait for the condition the test cares about (see `../../references/condition-based-waiting.md`). A test that sleeps for a fixed time will pass on a fast machine and fail under load — that is a new flaky test, not proof.
- For a bug with no test harness (a live-site config error, a missing environment variable), the regression check is the minimal reproduction itself, run before and after the change, with both outputs recorded.

### 3. Run the boundary tests — `MIN_BOUNDARY_TESTS = 2`

- At least two boundary tests, chosen from the isolation boundary:
  - One edge input (empty value, largest value, first item, last item — whichever edge the boundary named).
  - One adjacent-component check (the component next to the fix still behaves as before — for example, the partner-approval flow still works after the blocker flag fix, or the cart still totals correctly after the checkout fix).
- Record each boundary test, the command that ran it, and its result in the evidence file under `Verification`.

### 4. Run the full suite and the re-test

- Run the full test suite (`./gradlew test`, `npm test`, or the project's suite) — or, for a web deploy, the build plus the affected pages on the live URL. Record the command and the full result.
- Re-run the exact minimal reproduction steps from Phase 1 and record the outcome. The reproduction that triggered the bug must now produce the correct behaviour.

### 5. If the fix does not work — count, then question the architecture

- Count the failed fixes. If fewer than 3 have failed, return to Phase 2 and re-isolate with the new information — the isolation was wrong, not the effort.
- If 3 or more fixes have failed, stop and check the architecture signals:
  - Each fix revealed new shared state, coupling, or a problem in a different place.
  - A fix would require massive refactoring to implement.
  - Each fix created new symptoms elsewhere.
- If any signal is present, this is not a failed hypothesis — it is a wrong architecture. Do not attempt a fourth fix. Tell the user plainly: what was tried, which signal appeared, and whether the pattern is fundamentally sound or the team is sticking with it through sheer inertia. The next step is his decision, not another fix.
- If no signal is present after 3 failed fixes, return to Phase 2 with wider evidence, and say so in the return.

### 6. Add defense-in-depth

- A fix at the source stops this bug. Validation at every layer the bad data passes through makes the bug structurally impossible — the next code path, refactor, or mock cannot reintroduce it. See `../../references/defense-in-depth.md`.
- Add a check at each of the four layers: entry-point validation (reject invalid input at the boundary), business-logic validation (the data makes sense for this operation), an environment guard (refuse a dangerous operation in the wrong context — for example, refuse a destructive call outside a temp directory during tests), and debug logging (capture the context before the operation, so the next failure leaves a trail).
- Test each layer: try to bypass layer 1 and confirm layer 2 catches it. Record the four checks and their test results in the evidence file under `Verification`.
- Keep the checks small and in the code the fix touched. A validation layer in an unrelated file is a drive-by change — leave it out.

### 7. Apply the re-test gate — the verdict rule

All five checks must pass before the word "fixed" is used anywhere:

1. The exact reproduction steps from Phase 1 now produce the correct behaviour.
2. The regression test fails without the fix and passes with it.
3. The 2 boundary tests pass.
4. The full suite (or build plus affected pages) is green.
5. The hypothesis log shows the confirmed hypothesis the fix addresses.

- If all five pass, the verdict is `fixed`. Write the verification results into the evidence file under `Verification`, with commands and output quoted.
- If any check fails, the verdict is `not fixed yet`. Name the failed check, say what happens next (return to Phase 2 after 3 failed fixes, or refine the fix within the budget), and never use the word "fixed".

## Return contract

Return exactly this, nothing else:

- **Verdict:** `fixed` or `not fixed yet` (with the failed gate check named).
- **Fix:** the exact files changed and what changed in each.
- **Regression test:** the test name, the result without the fix (must be fail) and with the fix (must be pass), with commands run.
- **Boundary tests:** the 2 tests, their commands, and their results.
- **Full suite:** the command and the result.
- **Re-test:** the minimal reproduction re-run, and its outcome.
- **Gate checklist:** all five checks, each marked pass or fail.
- **Architecture review:** whether the 3-fix architecture check was triggered, which signals appeared, and what was decided with the user — or "not triggered: fewer than 3 failed fixes".
- **What was not checked:** any environment not re-tested (for example, tested on emulator but not on the real phone; tested locally but not on the live URL).
- **Evidence paths:** the evidence file and the hypothesis log.

## Rules

- No confirmed hypothesis, no fix. If Phase 3 ended in "root cause unknown", this phase does not run.
- Never claim "fixed" when any gate check fails. Say "not fixed yet" plainly and name the failed check.
- Never change code beyond the confirmed root cause. A fix that touches unrelated files is not a fix.
- Never delete logs or evidence to make a failure disappear. A failed gate check is recorded, not hidden.
- Never send anything outward (email, message, post, deploy announcement) without the user's explicit approval for that send. A fix is reported to the user first; he decides what goes out.
