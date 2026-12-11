---
name: dexpaprika-api
description: "Research and analyse decentralised-exchange (DEX) data with the DexPaprika API — token prices by contract address, pool liquidity and volume, OHLCV charts, technical indicators and live SSE streams across 36 chains. Use when the user asks about a DEX token or pool price, liquidity, volume, movers, charts or swaps, or names api.dexpaprika.com, streaming.dexpaprika.com or dexpaprika-cli. Do NOT use for centralised-exchange prices, coin market caps or exchange listings — that is coinpaprika-api."
---

# DexPaprika API (Muse)

Research and analyse on-chain DEX data — read-only. No trading, no swaps, no purchases, no financial advice, ever.

Source this skill is built from: `coinpaprika/skills` on GitHub, `dexpaprika-api/SKILL.md` version 2.14.1 (verified against the live API 2026-11-05 by its authors; this Muse version re-verified the public token endpoint live on 2026-11-16 — `GET /networks/ethereum/tokens/0xc02a…` returned WETH data, `GET /stats` returned HTTP 200). Full endpoint, error and trap tables live in `references/endpoints.md`; read that file before the first call of a session.

## Boundary — DexPaprika vs CoinPaprika (read this first)

| Question | Skill | Host |
|---|---|---|
| Price / liquidity / volume of a token **on a DEX pool**, pool details, swaps, OHLCV of a pool, DEX rankings | **dexpaprika-api (this skill)** | `api.dexpaprika.com` |
| Price / market cap / tickers of a coin, **centralised-exchange** listings and markets, global market stats | **coinpaprika-api** | `api.coinpaprika.com/v1/` |

If the user names a coin (e.g. "BTC price") without a chain, pool or contract address, that is a coinpaprika-api question — say so and route there. If they name a contract address, a network, a DEX (Uniswap, Raydium…) or a pool, stay here. Never answer a DEX question with centralised-exchange data or vice versa, and never mix the two hosts' numbers in one table without labelling which host each row came from.

## What the API is (grounded, 2026-11-16)

- DEX data covering 36 blockchains, 230+ DEXes, 36M+ liquidity pools, 33M+ tokens, over 96% of on-chain DEX volume. Built by the CoinPaprika team (operating since 2018).
- **No API key is needed for the public endpoints.** Keyless runs at 15 requests/minute per IP on 10,000 credits over a rolling 30 days. A free key (register at https://console.dexpaprika.com) raises that to 30/minute on 100,000 credits. Public data is delayed up to 60 seconds on both free tiers. Paid plans (Dev $30/month, Pro $99/month) are real-time on `api-pro.dexpaprika.com` and need a key.
- **Muse has no DexPaprika connector and no hosted MCP for this API.** The real tools are `muse.exec` with `curl` (REST) and `browser.search` / `browser.open` (docs, cross-checks). Do not claim a connector, an MCP server, or a `dexpaprika` tool exists in Muse. The original skill's MCP option is for Claude Desktop / Cursor / Windsurf only.
- The optional `dexpaprika-cli` is **not installed here and is never installed automatically**. Prefer plain `curl` REST calls. Install the CLI only if the user explicitly asks, only from a release tag, only after verifying the install script's SHA-256 (`1cd2759d86d915e3e63087d4199888b44efbe72dbef7b640c2eb89c687503125` for v0.12.0 — re-check the release before trusting it), and never pipe a remote script to a shell without that check. CLI commands, when used, always end `--output json --raw`.
- API keys, if the user ever supplies one, go in an environment variable (`DEXPAPRIKA_API_KEY`) or the `Authorization` header as the bare key alone — never in chat, never in a file, never in a skill, never in a URL. A key is never required to start, and never ask the user for one for public-endpoint work.

## Rules that never bend

1. **Read-only research. No financial advice. No trading actions.** Never recommend buying, selling, holding or swapping a token; never place, sign or submit a swap, order or transaction; never connect a wallet. Present data, label what it does and does not show, and say plainly when a conclusion would be advice. A price going up is a fact; "you should buy" is forbidden.
2. **Never claim what was not run or seen.** Every price, volume, liquidity and change figure in the answer must come from an API response fetched in this run, with the fetch time and the plan tier stated. A `browser.search` snippet never establishes a live price.
3. **Never guess an address.** Token and pool addresses come from `GET /search?query=…` or the known-address table in `references/endpoints.md`. A guessed address returns a plausible-looking wrong token.
4. **Approval before any outward action.** No email, message, post or send without the user's explicit approval for that action. Research itself needs no approval; anything that leaves the machine does.
5. **Token discipline.** Fixed budgets per run (see below). Never retry endlessly, never poll a stream or an endpoint in a tight loop, never burn the 30-day credit allowance chasing a live tick.
6. **Freshness check, once per session.** Before relying on this skill, fetch the first 400 bytes of the upstream skill and compare versions: `curl -s -r 0-400 https://raw.githubusercontent.com/coinpaprika/skills/main/dexpaprika-api/SKILL.md`. If the remote `version:` differs from 2.14.1, say so in the report and follow the remote file's endpoint table where it conflicts with `references/endpoints.md` — DexPaprika removes endpoints (HTTP 410) and reshapes responses.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task context (subagents do not inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files and the API responses on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Identify | `skills/identify/SKILL.md` | Route DEX vs CEX, resolve network + token/pool address via search, freshness check, pick effort tier |
| 2. Query | `skills/query/SKILL.md` | Run the REST calls (curl), handle pagination, plan gates and HTTP errors, save raw JSON to disk |
| 3. Analyse | `skills/analyse/SKILL.md` | OHLCV / indicators / screening / movers, with verification gates and the silent-ignore traps |
| 4. Monitor & report | `skills/monitor-and-report/SKILL.md` | Optional bounded SSE stream, then the structured report with sources, timestamps and limits |

## Effort tiers — scale to the question

| Tier | When | Budget |
|---|---|---|
| quick | One price, one token, one pool | ≤ 3 REST calls, no stream, no OHLCV |
| standard (default) | A token/pool work-up, a screen, a comparison | ≤ 15 REST calls, OHLCV + indicators allowed |
| deep | A sector screen, a multi-chain comparison, a research brief | ≤ 40 REST calls, one bounded stream (≤ 5 min, ≤ 25 subscriptions) |

Never run a deep tier on a quick question. Never present a quick tier as a verified report.

## Budgets and stop conditions (per run)

- Max 40 REST calls total; max 10 per single endpoint family. One request = one credit; a batch price call costs one credit per token (max 10 tokens); each delivered streaming update costs one credit.
- On HTTP 429: wait the `Retry-After` seconds, retry once. On a second 429, stop, report the limit, and offer to continue later. Never hammer.
- On HTTP 402 (credit allowance spent): stop — retrying does not help. Report it and the free-key registration link.
- On HTTP 403 `plan_required`: stop that endpoint — it needs Dev/Pro. Fall back to the pool endpoint on the token's busiest pool (see `references/endpoints.md`). Never retry a 403 as if it were transient.
- On HTTP 410: stop using that endpoint — it was removed. The body names the `replacement`; use it.
- If the token/pool cannot be resolved after 2 search attempts, stop and ask the user for the exact address or network instead of guessing.

## Return contract — every report

```text
Answer first (one paragraph, data only, no advice)
Key figures table: figure | value | source endpoint | fetched at (UTC) | plan tier
What the data does NOT show (gaps, delays, plan limits hit)
What was not checked
Sources: endpoint URLs actually called, in order
```

Prices are USD unless stated otherwise. Timestamps are Unix, RFC3339 or `yyyy-mm-dd`; relative offsets (`-24h`, `-7d`) are allowed. All timestamps in the report are UTC unless the user asked otherwise.

## Worked example

User: "What is WETH's price and busiest pool on Ethereum right now?"
Identify resolves `ethereum` + WETH `0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2` (known address, no search needed), tier quick. Query fetches `GET /networks/ethereum/tokens/0xc02a…` (price, `summary.price_usd`) and `GET /networks/ethereum/pools/search?token_address=0xc02a…&order_by=volume_usd_24h&limit=1`. Analyse checks the pool row's volume and liquidity are non-zero and the price matches the token endpoint within rounding. Report gives the price, the pool address and DEX, the fetch time, and the keyless tier — and no recommendation.
