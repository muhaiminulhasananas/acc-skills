---
name: claude-api-harden
description: "Phase 4 of claude-api — typed error handling, retry policy, cost check (caching, token counting, effort), and one verified run. Use last on every Claude API task, before any code is delivered."
---

# Harden — Errors, Retries, Cost, and One Verified Run

No code is delivered unverified. This phase ends with: the error chain in place, the retry policy set, the cost checked, and one real run completed (or a clear statement of why it could not run).

## Typed error handling — catch most-specific first

Always use the SDK's typed exception classes, never string-match error messages. Order `catch` clauses from the most specific subclass to the base class, with separate handling for retryable (429, ≥500, network) vs. non-retryable (other 4xx).

| HTTP | Meaning | Retryable | Python / TypeScript |
|---|---|---|---|
| 400 | `invalid_request_error` | No | `BadRequestError` |
| 401 | `authentication_error` | No | `AuthenticationError` |
| 402 | `billing_error` | No | `APIStatusError` (check `.type`) |
| 403 | `permission_error` | No | `PermissionDeniedError` |
| 404 | `not_found_error` | No | `NotFoundError` |
| 413 | `request_too_large` | No | `APIStatusError` (check `.type`) |
| 429 | `rate_limit_error` | Yes | `RateLimitError` |
| 500 | `api_error` | Yes | `InternalServerError` |
| 529 | `overloaded_error` | Yes | `APIStatusError` (check `.type`) |
| network | connection failure | Yes | `APIConnectionError` |

```python
import anthropic

try:
    response = client.messages.create(...)
except anthropic.NotFoundError as e:          # 404 — bad model ID
    print(f"Model not found: {e.message}")
except anthropic.RateLimitError as e:         # 429 — back off and retry
    retry_after = int(e.response.headers.get("retry-after", "60"))
    print(f"Rate limited. Retry after {retry_after}s.")
except anthropic.APIStatusError as e:         # any other non-2xx HTTP response
    print(e.status_code, e.message)
except anthropic.APIConnectionError:          # network failure before a response
    print("Network error. Check internet connection.")
```

In TypeScript, check `APIConnectionError` **before** `APIError` — there it is a subclass of `APIError`, unlike Python where it is a sibling. Every `APIStatusError` exposes a `.type` property (`"invalid_request_error"`, `"rate_limit_error"`, `"overloaded_error"`, …) — classify by type name when the status alone is ambiguous.

### The 400s that mean "your code is stale"

These are the most common failures on current models, and none of them is fixed by retrying:

- `temperature` / `top_p` / `top_k` sent on Fable 5/5.1, Opus 5.5/5/4.8/4.7 → remove the parameter.
- `budget_tokens` sent on those models → use `thinking: {"type": "adaptive"}`.
- `thinking: {"type": "disabled"}` on Fable 5/5.1 or Opus 5.5 → omit `thinking` and lower `output_config.effort` instead. (On Sonnet 5.5, send `{"type": "between_tools"}` at effort `high` or below.)
- `tool_choice` `any` / `tool` on Fable 5.1 / Opus 5.5 / Sonnet 5.5 → `{"type": "auto"}` + a prompt instruction, or structured outputs.
- `budget_tokens >= max_tokens` on older models → ensure `budget_tokens < max_tokens`.
- Typo in a model ID → 404. Use exact IDs only; `GET /v1/models` lists what the org can use.
- Thinking-block signature error ("bound to a different conversation") → stop editing history; strip the named block and every thinking block after it and retry once, or resend with `prefix_mismatch_behavior: "drop_block"` under the `thinking-binding-controls-2026-08-01` beta. Then fix the harness so it stops editing history.
- Both `ANTHROPIC_API_KEY` and `ANTHROPIC_AUTH_TOKEN` set → 401. Unset one.

## Retries — the SDK already does most of it

The SDK auto-retries connection errors, 408, 409, 429, and ≥500 with exponential backoff (default 2 retries). Set `max_retries` on the client or via `with_options()`; `max_retries=0` disables. Only write custom retry logic when you need behavior beyond the SDK's — and never retry non-retryable 4xx errors (except 429). For 429, respect the `retry-after` header; for 529, consider a different model (Haiku is often less loaded) or queue requests.

## Cost check — before the run

Levers in order: free wins first, tradeoffs after.

1. **Prompt caching** — `cache_control: {"type": "ephemeral"}` on the stable prefix; verify `cache_read_input_tokens` is non-zero on repeat requests.
2. **Token counting** — run `client.messages.count_tokens(...)` before a big request and print the estimated input cost. Judge cost per completed task, not per request.
3. **Effort** — the first quality-trading lever after the free wins. `low` for chat/classification/high-volume routes, `medium` as the cost-saving step-down where quality holds, `high` for intelligence-sensitive work, `max` only when correctness matters more than cost. Measure on a sample of real requests before raising a default.
4. **Model choice** — Haiku 5.5 for simple, speed-critical work; Sonnet 5.5 for high-volume production; Opus 5.5 as the default; Fable 5.1 only for the hardest reasoning. Never downgrade for cost without the user deciding — that is their call, not yours.

## The verified run

1. Compile / lint the code first. Fix every error locally before any live call.
2. **Get the user's approval for the live call** — every run spends real money. State the model, the estimated input cost from `count_tokens`, and what the call will do.
3. Run once against a small, real input. Log the `request-id` (`response._request_id`) with the result — it is what Anthropic support needs if something fails.
4. Check the result against the task: correct output, `stop_reason` is `end_turn`, no unexpected error, usage figures recorded (`input_tokens`, `output_tokens`, `cache_read_input_tokens`).
5. If the run fails, classify the error from the table above, fix the cause (not the symptom), and re-run only the failing part.

## Return contract

Deliver: the final code, the error chain and retry policy in place, the cost check (cache status, token-count estimate, effort/model choice and why), the verified run's result with its `request-id` and usage, and anything still untested. If the live run could not happen (no credentials, no approval), say so plainly — never present unrun code as verified.
