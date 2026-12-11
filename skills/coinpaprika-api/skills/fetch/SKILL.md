---
name: fetch
description: "Use when coinpaprika-api phase 1 has returned verified CoinPaprika IDs and live figures are needed: call the free public API with curl inside fixed budgets, save raw JSON to disk, and timestamp every figure."
---

# Fetch (CoinPaprika API, Phase 2)

Your job: call the live CoinPaprika free API for the verified IDs you were given, save the raw responses, and return the figures with their check time. You do no comparison and no recommendation.

## What you receive

The Identify phase return: verified `coinpaprika_id` values with their kind, plus the exact figures the user asked for (price, market cap, volume, change window, OHLCV window, exchanges, markets, global totals).

## Steps

### 1. Set up the evidence folder

Create `~/workspace/research/coinpaprika/<slug>/` where `<slug>` is a short kebab-case name for the question (for example `btc-price-2026-11-16`). Every raw response is saved here as `<endpoint>-<id>.json` before any figure is quoted. A figure quoted from a response that was not saved does not exist.

### 2. Call inside the budgets

- Max 10 API calls in this phase unless the orchestrator explicitly raised the budget for a wider sweep.
- Max 10 requests/second per IP — space calls out, never burst. Sleep 1 second between calls when making more than 3.
- Base URL: `https://api.coinpaprika.com/v1/` — no API key, no header, no registration.
- Use `curl -s` with a 15-second timeout (`-m 15`) and pipe through `jq` for extraction. Record the HTTP status of every call.

Standard calls:

```bash
curl -s -m 15 "https://api.coinpaprika.com/v1/tickers/{coin_id}?quotes=USD"
curl -s -m 15 "https://api.coinpaprika.com/v1/tickers?quotes=USD"
curl -s -m 15 "https://api.coinpaprika.com/v1/coins/{coin_id}/ohlcv/latest"
curl -s -m 15 "https://api.coinpaprika.com/v1/coins/{coin_id}/ohlcv/today"
curl -s -m 15 "https://api.coinpaprika.com/v1/coins/{coin_id}/markets"
curl -s -m 15 "https://api.coinpaprika.com/v1/exchanges/{exchange_id}/markets"
curl -s -m 15 "https://api.coinpaprika.com/v1/global"
curl -s -m 15 "https://api.coinpaprika.com/v1/price-converter?base_currency_id={from}&quote_currency_id={to}&amount={n}"
curl -s -m 15 -L "https://api.coinpaprika.com/v1/contracts/{platform_id}/{contract_address}"
curl -s -m 15 "https://api.coinpaprika.com/v1/tags/{tag_id}?additional_fields=coins"
```

Key ticker fields to extract: `id`, `name`, `symbol`, `rank`, `circulating_supply`, `total_supply`, `max_supply`, `quotes.USD.price`, `quotes.USD.volume_24h`, `quotes.USD.market_cap`, `quotes.USD.percent_change_1h`, `percent_change_24h`, `percent_change_7d`, `percent_change_30d`, `quotes.USD.ath_price`, `quotes.USD.ath_date`, `last_updated`. Key OHLCV fields: `time_open`, `time_close`, `open`, `high`, `low`, `close`, `volume`, `market_cap`.

### 3. Handle errors by the table, not by retrying blindly

| Status | Meaning | Action |
|---|---|---|
| `200` | Success | Save the JSON, extract the fields |
| `404` | Wrong ID | Stop that item, return it as failed, tell the orchestrator to re-run Identify — never guess a replacement ID |
| `402` | Paid endpoint on the free tier | Record the limit and the paid tier that unlocks it (`/tickers/simple`, `/key/info`, `/changelog/ids` need Starter and up; `/coins/mappings` needs Business and up; older OHLCV history needs Starter and up). Do not retry with a key |
| `429` | Rate limit | Wait 60 seconds, retry once. A second `429` ends the fetch phase — return the partial data labelled as partial |
| `5xx` or timeout | API unreachable | Retry once after 60 seconds, then return the failure with the time it happened |

### 4. Stamp every figure

Record the check time for the whole phase in Asia/Dhaka and UTC, plus each response's `last_updated` field where the API supplies one. A figure without a check time never leaves this phase.

## Return contract

Return exactly this, nothing else:

- **checked_at:** Asia/Dhaka time and UTC time of the fetch run.
- **results[]:** each with `coinpaprika_id`, `kind`, `endpoint`, `http_status`, `saved_file` (path under the evidence folder), and the extracted `figures` (field name → value, with units: USD for prices, percent for changes).
- **failed[]:** each with `coinpaprika_id`, `endpoint`, `http_status`, and the action taken from the error table.
- **limits_hit[]:** any `402` encountered, with the endpoint and the paid tier that unlocks it (or "none").
- **partial:** true/false — true when a `429` or `5xx` cut the run short.

## Rules

- No comparison, no trend reading, no recommendation — that is the next phase's job.
- Never present a figure from a cached page, a search snippet, or memory. The live call in this run is the only source.
- Never call a paid endpoint with a key, and never ask anyone for a key. The free tier is the whole scope of this phase.
- Never write a figure into chat from a response that was not saved to disk first.
