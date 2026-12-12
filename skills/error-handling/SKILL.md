---
name: error-handling
description: Design error handling that survives production — typed errors with stable codes, expected-failure result types, retry with backoff and jitter, circuit breakers, error boundaries, and user messages that never leak internals. Covers TypeScript, Python, and Go. Use when designing error types or API error contracts, adding retries for flaky dependencies, reviewing endpoints for swallowed failures, or fixing cascading outages.
---

# Error Handling

Most error-handling bugs are not missing `try/catch`. They are errors with
no identity (a string nobody can branch on), retries that amplify an outage,
and internal details shown to users while the logs say nothing. Design
errors as part of the API, because clients already depend on them.

## Decide first: expected failure or exception?

- **Expected failures** (not found, validation, conflict, insufficient
  funds) are normal outcomes. Model them as values: a `Result<T, E>` in
  TypeScript, a typed exception hierarchy caught at the boundary in Python,
  sentinel errors wrapped with `%w` in Go.
- **Exceptions** are for the unexpected: broken invariants, unavailable
  infrastructure. Let them propagate to one boundary handler that logs full
  context and returns a generic response.

Mixing the two — throwing for "user not found", returning null for "database
down" — makes every caller guess.

## Give every error a stable identity

A machine-readable `code` (stable across releases, documented for clients),
an HTTP status where relevant, a developer message with context, and a
separate user message. Example shape:

```ts
class DomainError extends Error {
  constructor(readonly code: string, message: string,
              readonly status = 500, readonly details?: unknown) {
    super(message); Object.setPrototypeOf(this, new.target.prototype);
  }
}
class NotFound extends DomainError {
  constructor(resource: string, id: string) {
    super('NOT_FOUND', `${resource} ${id} not found`, 404);
  }
}
```

Python mirrors this with a base exception carrying `code`/`status_code` and
one global handler; Go with `errors.Is/As` against sentinels. The language
differs, the contract does not: `{ "error": { "code": "...", "message": "..." } }`.

## Rules that prevent incidents

1. **Never swallow.** Every catch handles, rethrows with added context, or
   logs and converts. An empty catch is a future 3 a.m. mystery.
2. **Wrap, don't replace.** Preserve the original error as cause; add the
   operation and identifiers ("charging order 123"), never secrets.
3. **Log once, at the boundary**, with a correlation ID. Logging at every
   layer produces five copies and no story.
4. **Users get plain language and a next step** ("That file is too large —
   try under 10 MB"), never stack traces, SQL, or vendor error text.
5. **Async work must have an owner.** Fire-and-forget without a catch and a
   fallback is silent data loss.

## Retries: only for the transient, always bounded

Retry timeouts, connection resets, 429s, and 5xx from idempotent operations.
Never retry validation or auth failures (4xx will fail identically), and
never retry a non-idempotent write without an idempotency key. Use
exponential backoff with jitter, a max attempt count, and a total time
budget — and honour `Retry-After` when the server sends it. When a
dependency is down hard, a circuit breaker (fail fast after a failure
threshold, half-open probe to recover) protects both sides better than
every caller retrying in sync.

## UI boundaries

Wrap independently-failing regions in error boundaries with a useful
fallback and a retry action, so one broken widget does not blank the page.
Report boundary catches to the same logging pipeline as server errors.

## Worked example

Checkout calls a payment provider. Card declined → expected failure, typed
`PAYMENT_DECLINED`, user sees "Your card was declined — try another card",
no retry. Provider timeout → retry twice with jitter under the same
idempotency key; still failing → `PAYMENT_UNAVAILABLE`, order stays
pending, user told not to re-submit, alert fires with correlation ID. Same
endpoint, three different correct behaviours — that is the design work.

## Pitfalls

- Branching on error message text anywhere.
- Retrying everything "to be safe"; during an outage this is a self-DoS.
- Returning 200 with an error payload, breaking every client's assumptions.
- Catching broadly and converting distinct failures into one vague code.

## Verification gate

Tests cover: each typed error's code/status, retry stops at the budget and
skips non-retriable errors, unknown errors return the generic envelope while
logging detail, and no user-facing string contains internal identifiers.

## Reference

See [references/language-patterns.md](references/language-patterns.md) — TypeScript/Python/Go typed errors, Result pattern, API envelope, boundaries, retry/backoff, circuit breaker, user messages. Read it before running this skill on anything non-trivial; the checklist there is part of the procedure, not optional background.
