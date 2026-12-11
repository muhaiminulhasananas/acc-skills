---
name: n8n-workflow-patterns-verify
description: "Phase 4 of n8n-workflow-patterns — verify the hardened workflow: connection check, test with safe data, validation gate, and the silent-bug checklist. Never claim what was not run."
---

# Verify (n8n Workflow Patterns, Phase 4)

Prove the workflow works — or say exactly what is unproven. Validation passing is necessary, not sufficient.

## Inputs

- The hardened workflow JSON + hardening handoff from Phase 3.
- The sibling skill **n8n-validation-expert** for validation depth — hand off to it for a full validation pass instead of duplicating it here.

## Budgets

- Max 2 test runs per workflow before reporting back. A third run needs a new reason (a fix, not a hope). If a test cannot run (no instance, no test data), stop and report UNTESTED with the exact test to run — never fake a pass.

## Steps

1. **Check the connections object.** Read the workflow JSON's `connections` directly. Validation confirms connections are not broken; it does not confirm they are correct. Catch the valid-but-wrong wiring: a Merge whose `useDataOfInput` does not line up with the connection slot, a Switch fallback connected to nothing, a fan-out branch never wired onward, an error output going nowhere, an AI tool wired to `main` instead of `ai_tool`.
2. **Run the silent-bug checklist.** One line each, pass/fail, against the JSON:
   - SplitInBatches: `main[0]` (done) → Limit 1 → Aggregate; `main[1]` is the loop body; inner done[0] returns to the OUTER loop, not the aggregate.
   - Webhook: response sent AFTER the write; payload read from `$json.body`; HMAC over the raw body.
   - Fan-in: Aggregate, not Merge `combineAll`, for staggered parallel inputs.
   - Batch: cross-iteration accumulation uses static data — `$('Node Inside Loop').all()` returns only the last batch.
   - AI agent: answer read from `$json.output`; tools on `ai_tool`, model on `ai_languageModel`.
   - Scheduled: workflow timezone set explicitly; a 0-item run still logs.
   - Database: SELECT has a LIMIT; writes are upserts with the idempotency key; write nodes that feed downstream have `alwaysOutputData`.
3. **Test with safe data.** Manual trigger or provider test-mode event, never production data with real side effects. Confirm: output shape matches what consumers expect, every fan-out branch produced data, webhook status/body/headers are right, a replayed event changes nothing (idempotency), and a forced failure lands in the DLQ. **Real side effects fire during a test** — writes commit, messages send. Confirm with the user before any test with a user-visible side effect, or test against safe data first.
4. **Validation gate.** Run the workflow through **n8n-validation-expert** (or the user's instance validation) and fix every error; re-verify after each fix. A clean validation with a failed checklist item is still a fail — say which.
5. **Hand off** the verification record to Phase 5. Anything untested is labelled UNTESTED with the exact test the user should run — never "tested and working" without an execution to point at.

## Return contract

```
Connections check: pass / FAIL <wiring fault>
Silent-bug checklist: <pass count> / <total> — <each fail named>
Test: ran <what, with what data> → <result> / UNTESTED <exact test to run>
Idempotency replay: pass / fail / not run
Forced-failure DLQ test: pass / fail / not run
Validation: pass <tool used> / FAIL <errors>
Verdict: ready to activate / ready with warnings <list> / NOT ready <blockers>
```
