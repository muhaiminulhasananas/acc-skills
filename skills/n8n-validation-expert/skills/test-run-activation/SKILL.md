---
name: n8n-validation-test-run-activation
description: Phase 5 of n8n-validation-expert — run a test execution with safe data, inspect the output values rather than trusting a green status, walk the safe-activation checklist, and return a GO or NO-GO verdict. Use as the final phase before any activation. Do NOT use to fix errors or to activate the workflow yourself.
---

# Test Run and Activation (n8n Validation Expert, Phase 5)

Validation checks structure. Only a test run checks reality. Activate on the run, not on the validation.

## Inputs

- All findings from phases 2–4, context from phase 1, blind-spot list from phase 4.
- The workflow file and, in live mode, the instance URL and per-run API key.

## Steps

1. **Refuse to run without approval when the run has side effects.** If the workflow sends messages, writes rows, moves money, or calls a paid API, ask the user to approve this specific test run first, and say exactly what the run will do. Never run it on a silent assumption. For a run with no side effects, proceed and say what was run.
2. **Pick the run method by trigger type.**
   - Webhook, form, or chat trigger: fire it over HTTP with a sample payload. The workflow must be active for this path — if it is not, say so and use the pinned-data path instead.
   - Manual Trigger, Schedule, or sub-workflow (no HTTP entry point): use the pin-data path — prepare the run, build one sample item per listed node keyed by node name, each item wrapped as `{json: {...}}` (a flat object instead of an array of `{json}` items is the usual mistake), then run with that pinned data.
   - Quick manual run without pinned data: start a manual execution and poll the execution record for the outcome. Every node executes and every external call it makes is real — treat it as a side-effect run for approval.
3. **Inspect the output values, not the status.** A green execution with wrong values is a failed test. For each node on the happy path and each blind spot from phase 4, read the actual output items: fields present, values correct, item counts as expected, no `null` where a value was expected, no dropped items on Switch or IF branches. Record one line per checked node: node name, items in, items out, values inspected, pass or fail.
4. **Re-run after fixes.** A fix that follows a failed test triggers a fresh test run of the affected path. Max 2 test-run rounds after the first; if the workflow still fails, report the failing node and stop — do not keep re-running.
5. **Walk the safe-activation checklist.** Every item must be checked on the actual workflow, not assumed:
   - [ ] Errors: zero unresolved (phase 2 `valid: true`).
   - [ ] MUST FIX review items: zero outstanding (phase 3).
   - [ ] Warnings: every warning judged in phase 4; none unjudged.
   - [ ] Accepted advisories: logged with reason, reviewer, and date.
   - [ ] Error paths: every fallible node on a production path has a wired error branch that was inspected.
   - [ ] Credentials: every referenced credential verified or explicitly marked existence-unverified with the user's acceptance.
   - [ ] Test run: passed, with output values inspected per step 3.
   - [ ] Rollback: the user knows how to deactivate the workflow and what the previous working version was.
6. **Return the verdict.** GO only when every checklist item passes. Otherwise NO-GO, naming the exact blocking items. Never activate the workflow yourself — the user activates it. State the profile used and the date of the run in the verdict.

## Return contract

Return to the coordinator:

- `test_run:` method used, sample data description (never secret values), execution outcome, per-node output inspection lines.
- `test_rounds:` number used, max 3 total (1 first run + 2 re-runs).
- `checklist:` per-item pass / fail for the safe-activation checklist.
- `verdict:` GO or NO-GO, with the blocking items listed when NO-GO.
- `profile:` validation profile used. `run_date:` today's date.
