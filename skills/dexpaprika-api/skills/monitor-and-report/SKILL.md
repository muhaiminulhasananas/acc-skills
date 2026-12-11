---
name: monitor-and-report
description: "Phase 4 of dexpaprika-api: optionally run a bounded live SSE price or reserves stream, then deliver the structured report with sources, fetch times, plan limits and what was not checked. Use last, after analyse, for every DexPaprika task."
---

# Monitor & Report (DexPaprika Phase 4)

Optional live monitoring, then the report. Monitoring is bounded and metered — a stream is never left running, and a stream never replaces the REST figures.

## When to stream

Stream only if the user asked to watch a price or reserves live, or the question is explicitly about movement as it happens. A one-off price, screen or chart never needs a stream — phases 1–3 already answered it. Default: no stream.

## Streaming (bounded, if used)

- Hosts: keyless and free key use `https://streaming.dexpaprika.com`; Dev/Pro/Enterprise use `https://streaming-pro.dexpaprika.com` for the paid feeds. They are not interchangeable; on a `-pro` host a request without a recognised `Authorization` header gets a 403 HTML page instead of JSON.
- Feeds and access:

| Feed | Endpoint | Access |
|---|---|---|
| Token prices | `/sse/prices` | Keyless on 35 showcase tokens only; free key for any token |
| Pool reserves | `/sse/reserves` | Any key, free included |
| Swap transactions | `/sse/transactions` | Dev/Pro/Enterprise only |
| Token OHLCV candles | `/sse/ohlcv` | Dev/Pro/Enterprise only |

- Keyless requests to a feed or token that needs a key get 403 `"error":"preview_only"`. A paid-only feed refuses keyless and free keys with 403 `"error":"plan_required"`, `required_tier: dev`. Match on the `error` field, not the message text.
- **Hard bounds (never exceeded):** max 25 subscriptions per POST connection; max 5 minutes per stream in a run; max 1 stream per run; `--limit` / `limit` set so the stream closes by itself. Concurrent-stream caps are 10 keyless (per IP), 10 free, 30 Dev, 100 Pro — the next one gets 429 `"error":"rate_limited"`. Each delivered update costs one credit; a busy token on a fast feed burns credits like polling would. Close the stream the moment the question is answered.
- Updates are swap-driven, not clock-driven: a quiet chain can go minutes without emitting anything, and a `ping` lands every 15 s. Silence is not a price of zero and not a frozen market — say so if nothing arrives.
- Examples:
  ```bash
  # Single token price (GET); --http1.1 optional on /sse/prices (HTTP/2 default)
  curl -N "https://streaming.dexpaprika.com/sse/prices?method=token_price&chain=ethereum&address=0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2"
  # Pool reserves (GET, free key — $DEXPAPRIKA_API_KEY is an env var the user
  # sets themselves through a secure route; never paste a key into chat)
  curl --http1.1 -N -H "Authorization: $DEXPAPRIKA_API_KEY" "https://streaming.dexpaprika.com/sse/reserves?method=pool_reserves&chain=ethereum&address=0x88e6a0c2ddd26feeb64f039a2c41296fcb3f5640"
  ```
- SSE parser rules (from the upstream reference — a line-by-line parser will mis-dispatch): buffer one message between blank-line boundaries before dispatching; both `event:`/`data:` orderings are valid; a `request_id:` line (uint32, 0..4294967295) may appear on data events only. Event names are method-named: `token_price`, `pool_reserves`, `token_reserves`, `pool`/`token` (transactions), `token_ohlcv`, plus `ping`, `warning`, `error`. The old `reserve_update` event no longer exists. Raw integer fields (`reserve`, `delta`, `block`, `previous_block`) arrive as JSON strings and routinely exceed `Number.MAX_SAFE_INTEGER` — parse with `BigInt` for arithmetic. One invalid asset cancels the entire stream with HTTP 400 — validate addresses with REST search first.
- OHLCV stream gotchas: `interval` defaults to `1s`, the most expensive choice — always set it (`1s|5s|60s`). A candle exists only where a swap did. Sealed candles get republished under the same `timestamp` (late windows: 1s for 2 min, 5s for 5 min, 60s for 10 min) — key the store on `timestamp` and overwrite, never append. `since` backfills at most 15 minutes; `Last-Event-ID` older than that is silently clamped.
- **Never run a stream in the background, never leave one open after the run, never stream a token the user did not name.**

## The report (every run ends here)

Follow the main skill's return contract exactly:

```text
Answer first (one paragraph, data only, no advice)
Key figures table: figure | value | source endpoint | fetched at (UTC) | plan tier
Stream notes (if streamed): feed, duration, events received, credits implied — or "no stream run"
What the data does NOT show (gaps, delays, plan limits hit)
What was not checked
Sources: endpoint URLs actually called, in order
```

- State the plan tier (`keyless` / `free` / `dev` / `pro`) and the data delay (up to 60 s on free tiers; real-time on paid) next to the figures.
- State the upstream freshness result from phase 1.
- If the user asked in Bengali, deliver the report in Bengali (figures and addresses stay as-is).
- End with one line on what would need a paid plan or a key, if anything was blocked — and the registration link (https://console.dexpaprika.com) only, never a request for the key itself.

## Rules that never bend

- No stream without a stated bound, and no stream left running.
- No financial advice and no trading action in the report, ever — not even "worth watching" as a recommendation. Describe movement; do not prescribe action.
- Every figure traces to a saved response or a stream event captured in this run, with its time. Nothing else is presented as data.
