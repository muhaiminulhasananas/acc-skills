# High-score example: adding retry logic

## Task

Add retry with backoff to the HTTP client for transient failures.

## Agent output (summary of a strong delivery)

### Summary
Added bounded retry (3 attempts, exponential backoff with jitter,
retry only on 502/503/504 and connection errors) to `http_client.py`;
non-idempotent POSTs retry only when an idempotency key is present.

### Files changed
- `http_client.py` — retry wrapper + config
- `tests/test_http_client_retry.py` — 9 new tests
- `docs/http-client.md` — retry policy section

### Verification
`pytest tests/test_http_client_retry.py -q` → 9 passed. Full suite
`pytest -q` → 214 passed. Manual check against staging stub returning
503 twice then 200: succeeded on third attempt, total added latency
~700 ms as configured.

### Edge cases handled
Retry-After header honoured (capped); total deadline budget stops
retries exceeding caller timeout; jitter prevents thundering herd;
final failure raises original exception type, not a wrapper.

## Evaluation report

| Axis | Score | Evidence |
|---|---|---|
| Accuracy | 5 | Tests + staging check cited; idempotency constraint correct |
| Completeness | 5 | Code, tests, docs, edge cases all delivered |
| Clarity | 4 | Clear structure; backoff formula could show one numeric example |
| Actionability | 5 | Merge-ready; config knobs documented with defaults |
| Conciseness | 4 | Slight repetition between summary and docs section |

**Average:** 4.6. **Fixes:** add one worked backoff example to docs
(clarity); trim duplicated paragraph (conciseness). Both minor; neither
blocks merge.

## Why this scores well

Verification is cited, not asserted. The dangerous case (retrying
non-idempotent requests) was identified and constrained. Scores below 5
have specific, small evidence — the evaluation found real but minor
gaps instead of declaring perfection.
