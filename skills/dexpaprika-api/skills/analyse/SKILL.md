---
name: analyse
description: "Phase 3 of dexpaprika-api: analyse fetched DexPaprika data — OHLCV, technical indicators, pool and token screening, movers and comparisons — with verification gates and the API's silent-ignore traps. Use after query has saved raw JSON, before reporting."
---

# Analyse (DexPaprika Phase 3)

Turn saved responses into checked claims. Work only from the files phase 2 saved — never from memory, never from a search snippet.

## Inputs

- Phase 2 handoff + raw JSON under `~/workspace/research/dexpaprika/<slug>/` (`<slug>` = `<network>-<symbol>-<YYYY-MM-DD>`, as defined in the query phase).
- `~/.claude/skills/dexpaprika-api/references/endpoints.md` (OHLCV/indicator limits, window rules).

## Analyses (run only the ones the question asked for)

### 1. Price / pool work-up
- Token price: `summary.price_usd` from the token detail response. Cross-check against the busiest pool's price; flag a mismatch beyond rounding instead of smoothing it over.
- Busiest pool: highest `volume_usd_24h` from pool search for the token. Report pool address, DEX (`dex_id`), `liquidity_usd`, `volume_usd_24h`, `txns_24h`.

### 2. OHLCV (charts)
- Pool OHLCV: `GET /networks/{network}/pools/{pool_address}/ohlcv?start=-24h&interval=1h&limit=24`. Params: `start` (required; `-24h`, Unix, RFC3339 or `yyyy-mm-dd`), `end`, `interval` (`1m|5m|10m|15m|30m|1h|6h|12h|24h`), `limit` (default 10, max 1000), `inversed` (inverts the price ratio for USD-denominated prices from stablecoin-paired pools).
- Token OHLCV (USD across every pool) is **Dev/Pro only** on `api-pro.dexpaprika.com`; keyless/free get 403 `plan_required` — fall back to pool OHLCV on the busiest pool. Same params except no `inversed`; `interval` defaults to `24h`, `limit` to 10, so set both. A candle exists only for an interval in which the token traded — short intervals on quiet tokens have gaps, and the latest candle can still be open.
- Plan history limits: no key — `1h`+ over the last 24 h. Free key — `10m`+ over 7 days. Dev — every interval over 30 days. Pro/Enterprise — no plan limit. Outside the limits the API answers 403 naming the plan that allows it. `start=-24h` works on every plan.

### 3. Technical indicators
- Pool: `GET /networks/{network}/pools/{pool_address}/indicators?indicator=rsi&interval=1h&start=-24h`. `indicator`: `rsi`, `ema`, `macd`, `bbands`, `vwap`. Send **only** that indicator's parameters: `period` for rsi (14), ema (20), bbands (20), vwap (14); `fast_period` (12), `slow_period` (26), `signal_period` (9) for macd; `std_dev` (2) for bbands. Any other parameter answers 400 `invalid_param`.
- Response: `parameters` + `data`, oldest first, one point per completed candle. rsi/ema/vwap give `value`; macd gives `macd`, `signal`, `histogram`; bbands gives `upper`, `middle`, `lower`.
- RSI, EMA and MACD are smoothed: start ten or more periods before the first value relied on. Without a key the 24 h window is too short for RSI(14) to settle; a free key opens 7 days. Always pass `interval` (without a key it defaults to `1h`, otherwise `24h`).
- Token indicators: same path under `/tokens/{token_address}/indicators`, Dev/Pro only — otherwise use the pool endpoint on the busiest pool.
- **Indicators describe the past; they are not a prediction and never a buy/sell signal.** Say so in the claim, every time.

### 4. Screening and movers
- Pools: `GET /networks/{network}/pools/search` filters on volume (`_24h/_7d/_30d`), `liquidity_usd`, `txns_24h`, `price_usd`, price-change windows **24h, 6h, 1h, 5m**. Filter names are `price_change_percentage_{24h,6h,1h,5m}_{min,max}` and values are signed (`price_change_percentage_1h_max=-20` selects pools down 20% or more).
- Tokens: `GET /networks/{network}/tokens/search` takes **only the 24h window** for sorting and filtering. `order_by=price_change_percentage_1h` returns 400 on token search; the short-window `_min`/`_max` filters are accepted and **silently ignored**. Token rows carry `price_change_percentage_24h` only; `detailed=true` adds 6h/1h/5m volume-and-trade-count objects, not price changes.
- Cross-network screens (`GET /pools/search`, `GET /tokens/search`) use the same filters — except `token_address`, which is silently ignored there.
- Canonical sort fields: `volume_usd_24h`, `volume_usd_7d`, `volume_usd_30d`, `liquidity_usd`, `txns_24h`, `created_at`, `price_change_percentage_24h`, plus `price_usd` and the short windows (pools only) and `fdv_usd` (tokens only). Legacy names (`volume_usd`, `transactions`, `last_price_change_usd_24h`) return 400 on `/search`.

## Verification gates (every claim must pass)

1. **Two-source check for decisive claims:** a price or a ranking is confirmed by a second endpoint or a second call (e.g. token detail + busiest-pool price). A single response is a lead, not a finding.
2. **Filter-landed check:** when a filter was the point of the screen, compare against the unfiltered baseline (same call without the filter). If the filtered set is identical to the baseline, the filter was ignored or misspelled — say so, do not report the screen as filtered.
3. **Empty-means-what check:** an empty `results` is reported as "no rows returned (possible causes: …)" with the trap that fits — never as "nothing exists".
4. **Plan-limit check:** every 403/410 encountered is listed with its fallback; no paid-only figure is ever presented as if it had been fetched.
5. **No-advice check:** re-read each conclusion; any sentence that tells the user what to do with money is deleted and replaced with the data alone.

## Return schema (handoff to phase 4)

```text
CLAIMS (each: statement | evidence file + field | fetch time UTC | confidence: verified | single-source | unverified)
KILLED / UNVERIFIED: <claims that failed a gate, and why>
SCREEN RESULTS: <rows actually returned, with the filter proven to have landed>
LIMITS HIT: <plan gates, empty results, gaps in candles>
NO-ADVICE CHECK: passed (no recommendation in the claims)
```

## Rules that never bend

- Analyse only what phase 2 fetched. If a needed figure was not fetched, return it as "not fetched" — never fill it from training data or a search snippet.
- Indicators and price moves are descriptive history, never advice, never a prediction.
- A screen whose filter cannot be proven to have landed is reported as unfiltered.
