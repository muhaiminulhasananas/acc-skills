---
name: n8n-workflow-patterns-harden
description: "Phase 3 of n8n-workflow-patterns — add the error path, dead-letter queue, bounded retries, idempotency checks, webhook authentication, and human-in-the-loop gates, and enforce the secrets rules before any test runs."
---

# Harden (n8n Workflow Patterns, Phase 3)

Make the design safe to run. A workflow that only handles the happy path is unfinished — this phase is where the unhappy paths get built.

## Inputs

- The design handoff from Phase 2 (JSON path, spine, data contract, idempotency key).
- `references/pattern-catalog.md` — Pattern 9 (error handling) and Pattern 8 (human-in-the-loop) entries.

## Budgets

- Max 1 hardening pass per workflow. If hardening finds a design flaw (no idempotency key possible, irreversible step with no gate), send it back to Phase 2 with the exact flaw — do not paper over it here.

## Steps

1. **Add the error path.** Every workflow gets an Error Trigger workflow: normalize the error → notify the owner → write the failed item to the dead-letter queue (DLQ). The DLQ row carries workflow, node, item payload, error message, time, and retry count. No error output goes nowhere — check the `connections` object for unwired error outputs.
2. **Set the retry budget — fixed, never open-ended.** Node level: `retryOnFail: true`, `maxTries: 3`, `waitBetweenTries: 2000`. Workflow level: exponential backoff (2s → 4s → 8s; 5m → 15m for scheduled work), then DLQ and stop. A 429 means stop and respect `Retry-After` — never hammer a rate limit.
3. **Enforce idempotency.** Before any write, the workflow checks the idempotency key (event ID, sync window, job ID) against processed records and skips duplicates. A retried delivery must be a no-op the second time. Verify the check exists in the JSON — a comment saying "idempotent" is not a check.
4. **Lock the front door.** Webhooks: HMAC over the raw body (`rawBody: true`) or the provider's native trigger node; header/basic/JWT auth via credentials. Never compare a token in an IF node. Database: parameterized queries only, least-privilege user (read-only where the workflow only reads). AI agent workflows: any tool that fetches third-party content gets a human gate or read-only scopes before it can take an irreversible action.
5. **Gate the irreversible.** Refunds, payouts, deletions, publishing, customer-facing changes: the action exists ONLY on the approved branch of a Pattern 8 gate, with a timeout whose expiry path is reject, and a log of who approved, when, and what. Approval is per decision, per run.
6. **Secrets sweep.** Grep the workflow JSON for credential values, tokens, passwords, API keys. The only credential references allowed are credential IDs/names pointing at n8n's credential store. A real secret anywhere in the file fails this phase outright.
7. **Hand off** the hardened JSON + the error-path summary + the retry budget + the secrets-sweep result to Phase 4.

## Return contract

```
Error path: <Error Trigger → notify → DLQ, with DLQ location>
Retry budget: <max tries + backoff, per layer>
Idempotency check: <where it runs, what key>
Auth: <webhook auth method / db user / "n/a">
Human gates: <list, or "none — no irreversible step">
Secrets sweep: pass / FAIL <what was found>
Sent back to design: <flaw, or "none">
```
