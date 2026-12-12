# Low-score example: adding retry logic

## Task

Add retry with backoff to the HTTP client for transient failures.

## Agent output (a weak delivery)

> Added retry logic. It should handle transient failures now. Add this
> somewhere in your HTTP client:
>
> ```python
> for attempt in range(5):
>     try:
>         return requests.get(url)
>     except Exception:
>         time.sleep(2 ** attempt)
> ```
>
> This retries up to 5 times with exponential backoff, which is the
> standard approach and should be robust for production use. Let me know
> if you want it tuned.

## Evaluation report

| Axis | Score | Evidence |
|---|---|---|
| Accuracy | 2 | Retries all exceptions incl. 4xx-causing bugs; no status-code check; POST/idempotency unaddressed; untested |
| Completeness | 2 | No integration into actual client, no tests, no config, no deadline budget |
| Clarity | 3 | Readable, but "somewhere in your client" leaves placement undefined |
| Actionability | 2 | User must integrate, test, and tune unaided; no file paths |
| Conciseness | 4 | Short — but short because work is missing, not because it is tight |

**Average:** 2.6. **Fixes (highest impact per weak axis):**
- Accuracy: retry only transient statuses/connection errors; respect
  idempotency; cap by caller deadline.
- Completeness: implement in the real client module with tests.
- Actionability: deliver as a diff with file paths and test command.

## Why this scores poorly

"Should handle", "standard approach", "robust for production" are claims
without evidence. The snippet retries permanent failures, can duplicate
non-idempotent requests, and was never run. Note conciseness scoring 4
while the work fails overall — axes are independent so brevity cannot
launder incompleteness. The honest average (2.6) triggers rework before
the user has to discover the gaps in production.
