---
name: errors
description: "Use in a tool-design run after Contract, when the spec exists but its errors list is empty: design the error taxonomy and every error message — stable code, category, what was received vs expected, concrete correction, and whether retrying can help — so the agent can self-correct instead of failing silently. Returns the completed errors list for the spec."
---

# Errors (Tool Design, Phase 3)

Your job: give the tool a voice for its failures. An agent that gets "failed" has zero recovery signal and will either retry the same broken call in a loop or give up. Your errors tell it what went wrong, what to change, and whether retrying is worth it. You touch only the `errors` list of the spec — you do not redesign the schema.

## What you receive

Contract's JSON spec (with `errors: []`), the underlying API/CLI's real error behaviour if Inventory verified it, and today's date. Read the error taxonomy in `references/tool-spec-template.md` first.

## Steps

### 1. Enumerate every failure mode — from the real behaviour, not imagination

- Walk each parameter: wrong type, wrong format, missing required value, out-of-range value. Walk the call itself: not found, already exists, rate limited, auth failure, downstream unavailable, timeout.
- For each mode, check whether the underlying system actually produces it (Inventory's ground check, or one real call you make now). A mode the system cannot produce does not get an error code — note it as not applicable in one line.

### 2. Write each error to the five-field rule

Every error carries all five, no exceptions:

| Field | Rule |
|---|---|
| `code` | Stable `UPPER_SNAKE`, namespaced when the catalog needs it (`ORDER_NOT_FOUND`, never `Error 404`) |
| `category` | One of: `validation`, `not_found`, `conflict`, `rate_limited`, `auth`, `system` |
| `message` | What went wrong, naming the received value: `"Customer ID 'CUST-123' does not match required format"` |
| `expected` + `example` | The expected format/pattern and one concrete valid value |
| `resolution` + `retryable` | What the agent should do next, and whether retrying can help (`true`/`false` plus, for rate limits, a wait time) |

### 3. Classify retryability — this is the decision that stops retry loops

- `retryable: true` only for transient causes: rate limits (with `retry_after_seconds`), timeouts, downstream 5xx. The message states the wait.
- `retryable: false` for everything the agent can fix by changing the call (validation, not found) and everything retrying cannot fix (already processed, auth failure). For `conflict` cases like an already-processed refund, the resolution is to return the original result, never to retry.
- A tool whose errors are all `retryable: true` or all `retryable: false` is suspicious — check you did not miss a category.

### 4. Keep the taxonomy consistent across the catalog

- Same situation, same code, everywhere: a missing record is `NOT_FOUND` in every tool, never `MISSING` in one and `NO_SUCH_ORDER` in another.
- Same category vocabulary as the template. If the catalog already has an error code for this situation (Inventory's report), reuse it — do not invent a synonym.

## Return schema

```json
{
  "tool": "tool_name",
  "errors": [{"code": "...", "category": "...", "message": "...", "expected": "...", "example": "...", "resolution": "...", "retryable": true, "retry_after_seconds": 30}],
  "not_applicable": ["mode + one-line reason"],
  "reused_codes": ["code + source tool"]
}
```

The orchestrator merges `errors` into the spec's `errors` list.

## Rules that never bend

- No bare errors. A message without a correction and a retry verdict is unfinished.
- Never leak internals: no stack traces, no internal state, no credentials in any message or example.
- Never design an error that tells the agent to do something it cannot do (no "contact support" as the only resolution — give the agent an action it can take, or say plainly the task cannot continue).
- Every error code in the description Contract wrote must exist in this list, and every code in this list must be mentioned in the description. A mismatch is a P0 failure for Verify.
