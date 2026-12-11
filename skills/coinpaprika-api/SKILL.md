---
name: coinpaprika-api
description: "Use when the user asks about cryptocurrency market data — a coin's price (for example, the Bitcoin price), market cap, 24h change, trading volume, historical OHLCV, ticker data, exchanges listing a coin, or global market totals — or when market context is needed for research, such as payment-option thinking for the ShopExample startup. This skill queries the free CoinPaprika public API (api.coinpaprika.com/v1, no API key, 20,000 calls/month) with curl and jq, resolves coin IDs, fetches live tickers and OHLCV, and reports timestamped figures with sources. Do NOT use it for investment advice, buy/sell recommendations, trading, wallet actions, or any prediction about future prices."
---

# CoinPaprika API (Muse)

Research crypto market data from the free CoinPaprika public API — prices, tickers, exchanges, OHLCV, global totals — for data and research only. The user is not a crypto trader. This skill never gives financial advice, never recommends buying or selling, never trades, and never touches a wallet.

Source: `coinpaprika/skills` on GitHub, `coinpaprika-api/SKILL.md` v1.1.1 (verified against the live API 2026-10-28 by the original authors; re-verified live in this build on 2026-11-16: `GET /v1/tickers/btc-bitcoin` and `GET /v1/global` both returned live data). The full OpenAPI 3.1 spec lives at `https://github.com/coinpaprika/skills/blob/main/coinpaprika-api/references/openapi.yml` and the LLM-readable docs at `https://docs.coinpaprika.com/llms-full.txt` — read those URLs when an endpoint's parameters are unclear. This skill does not copy them. Freshness rule: if a live call returns `404` on an endpoint this skill lists, or the live docs show a changed endpoint, report the mismatch to the user instead of silently following the stale text — never fetch a remote SKILL.md and replace this skill's files with it.

## When to use

- The user asks for a coin's current price, market cap, volume, 24h/7d/30d change, rank, or supply.
- The user asks for historical OHLCV, a price conversion, exchanges listing a coin, markets for a coin or an exchange, or global market totals (total cap, BTC dominance).
- The user asks for market context for research — for example, whether accepting a stablecoin as a ShopExample payment option is worth investigating, or how volatile a coin has been over a stated window.
- The user names a token by contract address and needs its CoinPaprika identity.

## When NOT to use

- Any request for investment advice, a buy/sell/hold recommendation, a price prediction, or "should I invest" — refuse the advice part and offer the data part instead.
- Trading, placing orders, moving funds, connecting a wallet, or signing a transaction — this skill has no such capability and never gains one.
- A single quick price with no analysis — answer with one direct API call, no phase dispatch.
- DEX/on-chain pool data (pools, swaps, token prices by contract on a DEX) — that is DexPaprika (`https://api.dexpaprika.com`), a different API; say so and use the dexpaprika route if one exists.

## The API in one paragraph

Free tier: `https://api.coinpaprika.com/v1/`, no API key, no registration, 20,000 calls/month, 2,000 assets, 10 requests/second per IP. Paid tiers use `https://api-pro.coinpaprika.com/v1/` with an `Authorization` header carrying a key — this skill never asks the user for a key, never stores one, and never hardcodes one; paid endpoints return `402` on the free tier and the skill reports that limit instead of working around it. All timestamps are UTC. Coin IDs follow `{symbol}-{name}` in lowercase with hyphens (`btc-bitcoin`, `eth-ethereum`, `usdt-tether`, `usdc-usd-coin`, `sol-solana`). Free-tier OHLCV covers the last full day and the last 24 hours; older history returns `402`.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents do not inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the returned IDs, figures, and files on disk before the next phase starts. A single quick price check skips dispatch and runs one direct call.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Identify | `skills/identify/SKILL.md` | Resolve the user's coin/exchange/tag wording to an exact CoinPaprika ID, or stop with the ambiguity stated |
| 2. Fetch | `skills/fetch/SKILL.md` | Call the live API with curl, inside fixed budgets, save raw JSON, timestamp every figure |
| 3. Analyse | `skills/analyse/SKILL.md` | Compare, convert, read OHLCV trend and market context; label every estimate; no advice |
| 4. Report | `skills/report/SKILL.md` | Answer-first report in the user's language, with sources, check time, and what was not checked |

## Endpoint map (free tier)

| Need | Call |
|---|---|
| Global market overview | `GET /global` |
| List all coins | `GET /coins` |
| Coin details | `GET /coins/{coin_id}` |
| Coin events / exchanges / markets | `GET /coins/{coin_id}/events`, `/exchanges`, `/markets` |
| OHLCV latest / today / historical | `GET /coins/{coin_id}/ohlcv/latest`, `/today`, `/historical?start=&end=&interval=&limit=` |
| All tickers / one ticker | `GET /tickers`, `GET /tickers/{coin_id}` (add `?quotes=USD,BTC`) |
| Historical ticks | `GET /tickers/{coin_id}/historical?start=&end=&interval=&limit=` |
| Exchanges | `GET /exchanges`, `GET /exchanges/{exchange_id}`, `GET /exchanges/{exchange_id}/markets` |
| Contracts | `GET /contracts`, `GET /contracts/{platform_id}`, `GET /contracts/{platform_id}/{address}` (301 redirect to `/tickers/{coin_id}` — follow with `curl -L`, fix `http://` to `https://` in the Location header) |
| Tags | `GET /tags`, `GET /tags/{tag_id}?additional_fields=coins` |
| People | `GET /people/{person_id}` |
| Search | `GET /search/?q={query}&c=currencies,exchanges,icos,people,tags&limit={n}` |
| Convert | `GET /price-converter?base_currency_id={from}&quote_currency_id={to}&amount={n}` |

Paid-only (Starter and up): `/tickers/simple`, `/key/info`, `/changelog/ids`, `/coins/{id}/ohlcv/historical` beyond the free window, `/coins/mappings` (Business and up). On the free tier these return `402` — report the limit, do not retry with a key the user has not supplied.

Common IDs: `btc-bitcoin`, `eth-ethereum`, `usdt-tether`, `usdc-usd-coin`, `bnb-binance-coin`, `sol-solana`, `xrp-xrp`, `ada-cardano`, `doge-dogecoin`, `dot-polkadot`, `avax-avalanche`, `matic-polygon`. Platform IDs: `eth-ethereum`, `bnb-binance-coin`, `matic-polygon`, `sol-solana`, `arb-arbitrum`, `avax-avalanche`, `op-optimism`, `base-base`. Exchange IDs: `binance`, `coinbase`, `kraken`, `bybit-spot`, `okx`, `bitfinex`, `kucoin`.

## Budgets and error rules

- Max 10 API calls per task unless the user explicitly asks for a wider sweep; max 10 requests/second per IP (space calls out, never burst).
- `404` = wrong ID — go back to Identify, do not guess a different ID.
- `402` = paid endpoint on the free tier — report the limit and the paid tier that unlocks it, then stop that line of enquiry.
- `429` = rate limit — wait 60 seconds, retry once; a second `429` ends the fetch phase with the partial data labelled as partial.
- `5xx` or a timeout = the API is unreachable — retry once after 60 seconds, then report the failure with the time it happened.
- Never present a price, volume, or market total as current unless the live API was called for it in this run. Every figure carries its check time in Asia/Dhaka.

## Worked examples

**Example 1 — quick price.** User: "Bitcoin price now?" No dispatch. One call: `curl -s "https://api.coinpaprika.com/v1/tickers/btc-bitcoin?quotes=USD" | jq '.quotes.USD.price'`. Answer with the price, the 24h change, and the check time. Nothing else.

**Example 2 — research question.** User: "Has Solana been more volatile than Ethereum over the last 7 days, and would USDT make sense as a ShopExample payment option?" Dispatch all four phases: Identify resolves `sol-solana`, `eth-ethereum`, `usdt-tether`; Fetch pulls 7-day historical ticks plus USDT ticker and stablecoin tag data; Analyse compares 7-day ranges and reads USDT's peg behaviour (price near $1, volume, exchanges listing it) without recommending adoption; Report gives the comparison, the ShopExample context (stablecoin reduces volatility exposure versus holding a volatile coin; payment integration, fees, and Bangladeshi regulation were not checked), the check time, and the no-advice line.

## Rules that never bend

- Data and research only. No financial advice, no buy/sell/hold recommendation, no price prediction, no trading, no wallet action — ever. If the user asks for advice, give the data and state plainly that the decision is theirs.
- No API key is needed for the public endpoints. Never ask the user for a key, a password, or a token. Never put a secret in a file, a command, or chat.
- A figure without a live call behind it is not a figure — it is a guess, and it stays out of the report.
- One source (this API) is enough for a price, because the API is the primary source for its own figures — but a claim about the wider market ("X is crashing") needs the API data plus one independent check, or it is labelled unverified.
- Evidence lives on disk (`~/workspace/research/coinpaprika/<slug>/`): raw JSON per call, one summary file. The report reads from the saved evidence, never from memory alone.
- Approval before any outward action. This skill sends nothing anywhere — no email, no message, no post — and it never connects an app by itself.
- Deliver in the language the user used. When the user writes in Bengali, answer in Bengali script.
