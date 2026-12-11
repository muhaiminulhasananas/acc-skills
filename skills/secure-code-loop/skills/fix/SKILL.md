---
name: secure-code-loop-fix
description: "Use when the hunt returns findings (phase 5: fix) — fix findings by root cause: reproduce, isolate, hypothesize, test, fix, verify, one finding at a time, with a passing re-test as the only proof a fix holds. Do NOT use to guess a fix without investigating, to fix two findings in one edit, or to claim a fix works without re-running the test."
---

# Fix (Secure Code Loop, Phase 5)

Fix the cause, not the symptom — one finding at a time, with a passing re-test as the only proof. A fix without a re-test is an unproven fix.

## Inputs

- The findings table from phase 4, ordered by severity.
- The code, the tests, and the threat list.

## Steps

1. **Work in severity order.** CRITICAL first, then HIGH, then MEDIUM, then LOW. A LOW fix never jumps ahead of an open CRITICAL.
2. **Reproduce the finding with a failing test.** Before touching any code, write the test that shows the bug or the hole: the injection payload that reaches the query, the request that reaches another user's data, the login attempt that bypasses the lockout. Run it and watch it fail. If the test passes, the finding is wrong — return it to the hunt with the evidence instead of fixing it.
3. **Isolate the cause.** Narrow the failure to the smallest piece of code that produces it. Read the surrounding function in full. A fix applied to the wrong place hides the finding and leaves the hole open.
4. **Write the hypothesis down.** One line: what is broken and why. "The query concatenates rider_id, so an attacker controls the SQL" is a hypothesis. "Something is wrong with the query" is not.
5. **Fix the smallest thing that removes the cause.** Parameterize the query, add the ownership check, replace the fast hash, tighten the validation. Do not rewrite the surrounding function, do not add a second control in the same edit — one finding, one fix. Each fix carries a contract: the unsafe region, the fix approach, and the acceptance criteria (what the re-test must show). A fix that does not meet its acceptance criteria is rejected, with the reason named: `finding-not-cleared` (the vulnerable pattern still matches), `new-finding-introduced` (the fix opened another hole), `no-change` (the edit changed nothing), or `parse-error` (the edit does not parse).
6. **Verify with a re-test.** Run the reproduction test from step 2, then the full suite. The fix holds only when the reproduction test passes and the full suite stays green. If the re-test fails, the fix is wrong: go back to step 4 with the new evidence. Max 2 attempts per finding — after the second failed attempt, mark the finding open and move to the next one.
7. **Record the evidence.** Finding id, hypothesis, files changed, the reproduction test, and the passing re-test output. A fix with no quoted test output is unproven.

## Return contract

Return to the coordinator:

- `fixed:` finding id → hypothesis → files changed → reproduction test → passing re-test output.
- `open:` findings that survived 2 attempts, with both attempts and their test output quoted.
- `returned:` findings the reproduction test disproved, with the evidence.
- `residual_worklist:` findings with no passing edit and every advisory item, so nothing is silently dropped.

## Rules

- One finding per edit. Two findings in one edit cannot be verified separately.
- Never claim fixed without a passing re-test. Never.
- Never report a finding fixed without a passing re-test and a clean hunt pass over the changed lines.
- Never weaken a test to make a fix pass. A test that fails against correct code is a wrong test — fix the test, and say so in the return.
- Never edit the gate's verdict, the threat list, or another phase's output. This phase fixes findings and reports evidence.
- Demo data only. No real credential, token, or personal record in a reproduction test.

## Example

Finding F-1 (CRITICAL, SQL injection at `api.py:42`). Reproduction test: request with `rider_id` set to `1 OR 1=1` returns another rider's rows — test fails, the hole is real. Hypothesis: the query concatenates the id. Fix: bound parameter. Re-test: the same request returns only rider 1, full suite green. Fixed, with evidence.
