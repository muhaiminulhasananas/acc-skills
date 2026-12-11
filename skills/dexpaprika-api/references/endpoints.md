# DexPaprika — Endpoint, Error and Trap Reference

Condensed from the upstream skill `coinpaprika/skills`, `dexpaprika-api/SKILL.md`
version 2.14.1 (verified against the live API 2026-11-05 by its authors) and its
references (`cli-reference.md`, `streaming-api.md`, `openapi.yml`), re-checked
live on 2026-11-16 (`GET /networks/ethereum/tokens/0xc02a…` returned WETH data;
`GET /stats` returned HTTP 200). If the upstream version moves, the upstream
file wins — see the freshness check in the main skill.

## Hosts and plans

| Host | Who | Notes |
|---|---|---|
| `https://api.dexpaprika.com` | Keyless + free key | Public data delayed up to 60 s |
| `https://api-pro.dexpaprika.com` | Dev / Pro / Enterprise key | Real-time; a free key here returns 403 |
| `https://streaming.dexpaprika.com` | Keyless + free key | SSE feeds |
| `https://streaming-pro.dexpaprika.com` | Dev / Pro / Enterprise key | Paid SSE feeds |

| Plan | Price | Rate | Credits (rolling 30 days) |
|---|---|---|---|
| Keyless | $0 | 15 req/min per IP | 10,000 |
| Free key (https://console.dexpaprika.com) | $0 | 30 req/min | 100,000 |
| Dev | $30/month | 120/min | 500,000 |
| Pro | $99/month | 500/min | 5,000,000 |

One request = one credit; a batch price call costs one credit per item; each
delivered streaming update costs one credit. A 402 carries no `resets_at` —
the allowance rolls over 30 days, it does not reset on the 1st. Read the
`x-api-plan` response header (`keyless`, `free`, `dev`, `pro`); on the free
host an unreadable key is ignored rather than rejected, so the header is the
only proof of which tier served the call. A key is sent as the entire
`Authorization` header value — the bare key alone, nothing in front of it.

## Endpoint table (current — use only these)

| Need | Endpoint |
|---|---|
| List all networks | `GET /networks` |
| DEXes on a network | `GET /networks/{network}/dexes` (page-based) |
| Top / filter pools on a network | `GET /networks/{network}/pools/search` |
| Filter pools across all networks | `GET /pools/search` |
| Pool details | `GET /networks/{network}/pools/{pool_address}` |
| Pool OHLCV | `GET /networks/{network}/pools/{pool_address}/ohlcv` |
| Pool indicators (rsi, ema, macd, bbands, vwap) | `GET /networks/{network}/pools/{pool_address}/indicators?indicator=rsi` |
| Pool transactions (Dev/Pro) | `GET /networks/{network}/pools/{pool_address}/transactions` on `api-pro` |
| Token price + data | `GET /networks/{network}/tokens/{token_address}` |
| Pools containing a token | `GET /networks/{network}/pools/search?token_address={token_address}` |
| Filter / top tokens on a network | `GET /networks/{network}/tokens/search` |
| Filter tokens across all networks | `GET /tokens/search` |
| Token OHLCV, USD across all pools (Dev/Pro) | `GET /networks/{network}/tokens/{token_address}/ohlcv` on `api-pro` |
| Token indicators (Dev/Pro) | `GET /networks/{network}/tokens/{token_address}/indicators` on `api-pro` |
| Batch token prices (array, max 10) | `GET /networks/{network}/multi/prices?tokens={addr1},{addr2}` |
| Pools for a DEX | `GET /networks/{network}/pools/search?dex_name={dex_id}` |
| Search tokens / pools / DEXes | `GET /search?query={term}` |
| Platform statistics | `GET /stats` |
| Usage / plan | `GET /usage` |

Search rows arrive under `results`, with cursor pagination (`has_next_page`,
`next_cursor`); `limit` defaults to 50, max 100. Paging needs a key — keyless
`cursor` returns 403 `plan_required`.

## Removed endpoints (HTTP 410 — never call)

`/networks/{network}/pools`, `/pools`, `/networks/{network}/pools/filter`,
`/networks/{network}/tokens/filter`, `/networks/{network}/tokens/top`,
`/networks/{network}/tokens/{token_address}/pools`,
`/networks/{network}/dexes/{dex}/pools`. The 410 body names the replacement.

## Error table

| HTTP | Meaning |
|---|---|
| 200 | OK (still check for the silent-ignore traps below) |
| 400 | Bad params |
| 401 | Key present and rejected |
| 402 | Credit allowance spent — retrying does not help |
| 403 | Wrong host for the key (`wrong_host`), or paid-only endpoint (`plan_required`, `required_tier` names the plan) |
| 404 | Not found |
| 410 | Endpoint removed — body names the `replacement` |
| 429 | Rate limited — wait `Retry-After`, retry once |
| 500 | Server error |

## Silent-ignore traps (the expensive ones)

- Misspelled filter name: ignored, not rejected — a typo returns 200 with a full, unfiltered set. Compare with an unfiltered baseline.
- Cross-network `GET /pools/search` ignores `token_address`. Use the per-network search for a token's pools.
- Repeating `token_address` uses only one value (order not guaranteed).
- `dex_name` takes the dex **id** (`uniswap_v3`), case-insensitive — a display name (`Uniswap V3`) returns 200 with empty `results`.
- Token search: only the 24h price-change window sorts/filters. Short windows (`1h`, `6h`, `5m`) return 400 as `order_by` and are silently ignored as filters. `detailed=true` adds volume/trade-count objects for 6h/1h/5m, not price changes.
- Free tiers: search is an hour behind — pools/tokens created in the last 60 minutes are invisible with no error. Pool/token detail endpoints answer at any age.
- URL paths use `network` / `token_address`; JSON responses use `chain` / `id` for the same values.
- Legacy sort names (`volume_usd`, `transactions`, `last_price_change_usd_24h`) return 400 on `/search`. Canonical: `volume_usd_24h`, `volume_usd_7d`, `volume_usd_30d`, `liquidity_usd`, `txns_24h`, `created_at`, `price_change_percentage_24h`, plus `price_usd` and short windows (pools only), `fdv_usd` (tokens only).

## OHLCV and indicator limits by plan

| Plan | OHLCV history |
|---|---|
| No key | `1h`+ intervals, last 24 h |
| Free key | `10m`+ intervals, 7 days |
| Dev | Every interval, 30 days |
| Pro / Enterprise | No plan limit |

Pool indicators follow the same limits. Token OHLCV/indicators need Dev or
above. `start=-24h` works on every plan. OHLCV intervals:
`1m|5m|10m|15m|30m|1h|6h|12h|24h`; `limit` default 10, max 1000.

## Known token addresses (do not guess others — search instead)

| Token | Chain | Address |
|---|---|---|
| WETH | ethereum | `0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2` |
| USDC | ethereum | `0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48` |
| USDC | polygon | `0x2791bca1f2de4661ed88a30c99a7a9449aa84174` |
| USDC | solana | `EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v` |
| SOL | solana | `So11111111111111111111111111111111111111112` |

## Common network IDs (always lowercase)

`ethereum`, `solana`, `bsc`, `polygon`, `arbitrum`, `base`, `avalanche`,
`optimism`, `sui`, `ton`, `tron`. Full list: `GET /networks`.

## Streaming feeds (summary — full detail in the monitor-and-report sub-skill)

| Feed | Endpoint | Access |
|---|---|---|
| Token prices | `/sse/prices` | Keyless on 35 showcase tokens; free key for any token |
| Pool reserves | `/sse/reserves` | Any key, free included |
| Swap transactions | `/sse/transactions` | Dev/Pro/Enterprise, `streaming-pro` host |
| Token OHLCV candles | `/sse/ohlcv` | Dev/Pro/Enterprise, `streaming-pro` host |

25 subscriptions per POST connection; concurrent streams 10 keyless / 10 free /
30 Dev / 100 Pro; `ping` every 15 s; updates are swap-driven, not clock-driven.

## Docs

- Docs: https://docs.dexpaprika.com
- Rate limits: https://docs.dexpaprika.com/knowledge-base/rate-limits
- Pricing: https://dexpaprika.com/api/pricing
- Support: user@example.com
- SDKs: Go, Python, TypeScript, PHP — https://github.com/coinpaprika (dexpaprika-sdk-*)
