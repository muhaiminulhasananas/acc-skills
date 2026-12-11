---
name: n8n-workflow-patterns-deliver
description: "Phase 5 of n8n-workflow-patterns — deliver the importable workflow JSON with import steps, or the Zapier translation on Route B, plus a handoff doc and the final return contract."
---

# Deliver (n8n Workflow Patterns, Phase 5)

Hand the user something they can run — and tell them honestly what state it is in.

## Inputs

- The verification record from Phase 4 (verdict, test status, warnings, blockers).
- The workflow JSON file (Route A) or the Zapier step list (Route B).

## Budgets

- One delivery pass. If the verdict is NOT ready, deliver the JSON with the blockers listed — never hold the file hostage, and never soften the verdict to make the delivery look better.

## Steps

1. **Route A — deliver the JSON.** The importable workflow file under `~/workspace/`, plus import steps: n8n UI → Workflows → Import from file → fill in each credential (named in the handoff) → set the workflow timezone → run the Phase 4 test again after import → activate only with the user's explicit approval. If the user supplied their instance URL + API key for this run, the workflow may be pushed through n8n's REST API instead — the key is used once, never stored, never written into any file.
2. **Route B — deliver the Zapier translation.** The same pattern as Zapier steps: trigger → action(s) → filter/paths → output, naming the exact Zapier trigger/action apps. Note what Zapier cannot do that the n8n pattern could (e.g. no SplitInBatches equivalent — large batches need a code step or chunked zaps), so the user is not surprised later.
3. **Write the handoff doc** next to the JSON (`<slug>-handoff.md`): pattern, route, spine, credentials to fill in, timezone, idempotency key, error path + DLQ location, retry budget, test status, what was not checked, and the activation step. The handoff is the memory of this run — a later session should be able to pick the workflow up from it alone.
4. **Activation needs approval.** Never activate a workflow in the same turn it was delivered unless the user explicitly approved activation for that run. On the deep tier, activation follows a dry-run review with the user.
5. **Report the final return contract** (see the main skill). End with what was not checked — every delivery names its gaps.

## Return contract

```
Pattern: <name + number>
Route: A (n8n instance) / B (Zapier) + why
Workflow file: <path to importable JSON, or "none — Route B">
Zapier steps: <list, Route B only>
Nodes: <count> — <one-line spine>
Idempotency key: <what it is, or "n/a — read-only workflow">
Error path: <Error Trigger → DLQ → notify, with retry budget>
Test status: tested <what ran, what it proved> / UNTESTED <exact test to run>
Not checked: <what was not verified>
Activation: needs user approval / activated <when, by whom>
```
