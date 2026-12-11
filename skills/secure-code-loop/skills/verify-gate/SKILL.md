---
name: secure-code-loop-verify-gate
description: "Use when the fix phase reports done (phase 6: verify gate) — the final gate before delivery: re-run the full test suite, re-run the secrets scan and dependency check, confirm every CRITICAL and HIGH finding is closed with evidence, and list remaining risks in writing. Do NOT use to edit code, to waive a finding, or to pass a gate on a previous run's results."
---

# Verify Gate (Secure Code Loop, Phase 6)

The last check before anything is delivered. The gate runs everything fresh, trusts no earlier report, and either passes the work or sends it back with the exact failing item. The gate never edits code.

## Inputs

- The threat list from phase 1, the findings table from phase 4, the fix evidence from phase 5, and the test results from phase 3.
- The code as it stands now, and the round count from the coordinator.

## Steps

1. **Re-run the full test suite from scratch.** Run every test with `muse.exec` and read the full output. A suite that passed an hour ago is not evidence — only this run counts. Record the command and the output.
2. **Re-run the secrets scan.** Search the changed files for key, token, password, secret, private key, and credential patterns, in code, comments, tests, and config. Any literal secret value fails the gate at once.
3. **Re-check the dependencies.** Confirm every dependency the change adds or touches has no known-vulnerable version in the check from phase 4. A new vulnerable version introduced after phase 4 fails the gate.
4. **Re-check the auth controls.** Confirm the login, session, and access paths still carry the controls the threat list demanded: constant-time compare, one generic error, rate limit with lockout, ownership check on cross-user actions. One missing control fails the gate.
5. **Close the findings.** For each CRITICAL and HIGH finding, confirm a passing re-test exists in the fix evidence. The gate fails on any open CRITICAL or HIGH finding. A MEDIUM or LOW finding may stay open only when the user has accepted it in his own words and the acceptance is written into the gate report — never silently.
6. **Write the verdict.** PASS: every test green, no secret found, no vulnerable dependency, every CRITICAL and HIGH finding closed with evidence. FAIL: anything else, with the exact failing item named (test name, finding id, file and line).
7. **On FAIL, send the work back.** Return the exact failing item to phase 5 (fix), then phases 3–4 re-run on the changed code, then this gate runs again. Increment the round count. Max 6 rounds. After the 6th failed round, stop and report FAIL with every open item and its evidence — the loop never runs a 7th round.
8. **List the remaining risks in writing.** Risks the loop could not remove (no MFA yet, a dependency with no patched version, a control the user has not approved) are written in the gate report as remaining risks. A remaining risk is never called safe. A clean score is not a complete security assessment — the gate lists what it checked and what it could not check.
9. **Enforce the output embargo.** No code, no file, no summary, and no "done" leaves this skill until this gate returns PASS. If the round budget is spent and the gate still fails, the only output is the failure report: what is open, the evidence for each open item, and the next step. A clean test run is not a pass — only this gate's PASS verdict releases output.

## Return contract

Return to the coordinator:

- `verdict:` PASS or FAIL, with the round count.
- `evidence:` the test command and its output, the secrets scan command and its output, the dependency check result.
- `closed:` each CRITICAL and HIGH finding with its passing re-test.
- `open:` each finding still open, with the attempts and evidence.
- `remaining_risks:` the written list from step 8.

## Rules

- The gate never edits code. A gate that edits code is a fix phase wearing a gate's name.
- The gate never passes on a previous run's results. Only this run counts.
- The gate never waives a finding. Only the user accepts a risk, in his own words.
- The gate never promises unhackable code. PASS means the loop's checks are green and the remaining risks are written down — nothing more.
- Demo data only. A real secret found by the scan is reported as "secret found at file:line" with its value redacted, never quoted.

## Example

Gate run, round 2: full suite 14 passed, 0 failed; secrets scan clean; dependencies clean; F-1 closed (re-test output quoted), F-2 closed (re-test output quoted). Verdict: PASS, round 2. Remaining risks: no MFA on the rider login yet — listed, not hidden.
