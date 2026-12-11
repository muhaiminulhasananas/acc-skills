---
name: identify
description: "Use when starting a coinpaprika-api run, before any price or market call: resolve the user's coin, exchange, tag, person, or contract-address wording to one exact CoinPaprika ID, or stop with the ambiguity stated."
---

# Identify (CoinPaprika API, Phase 1)

Your job: turn the user's wording into one exact CoinPaprika ID per item asked about. You make no price call and no analysis. You return IDs the fetch phase can call without guessing.

## What you receive

The user's question, as asked, plus any context the orchestrator has (earlier conversation, the user's own records it already checked).

## Steps

### 1. Take the obvious IDs first

If the user already gave a CoinPaprika ID (`btc-bitcoin`), or a symbol plus name that maps to the known pattern `{symbol}-{name}` in lowercase with hyphens, record it as a candidate and still verify it in step 3 — a pattern match is not proof the ID exists.

Known IDs to trust only after verification: `btc-bitcoin`, `eth-ethereum`, `usdt-tether`, `usdc-usd-coin`, `bnb-binance-coin`, `sol-solana`, `xrp-xrp`, `ada-cardano`, `doge-dogecoin`, `dot-polkadot`, `avax-avalanche`, `matic-polygon`. Known exchange IDs: `binance`, `coinbase`, `kraken`, `bybit-spot`, `okx`, `bitfinex`, `kucoin`. Known platform IDs: `eth-ethereum`, `bnb-binance-coin`, `matic-polygon`, `sol-solana`, `arb-arbitrum`, `avax-avalanche`, `op-optimism`, `base-base`.

### 2. Search for anything else

For any coin, exchange, tag, or person you cannot map from the pattern, call the search endpoint once per distinct query (max 5 search calls in this phase):

```bash
curl -s "https://api.coinpaprika.com/v1/search/?q={query}&c=currencies,exchanges,icos,people,tags&limit=5"
```

For a contract address, call:

```bash
curl -s -L "https://api.coinpaprika.com/v1/contracts/{platform_id}/{contract_address}"
```

The contract call returns a 301 redirect to `/tickers/{coin_id}`; follow it with `-L` and read the coin ID from the final response. If the platform is unknown, ask the orchestrator — do not try every platform in turn.

### 3. Verify every candidate ID

Call `GET /coins/{coin_id}` (or `GET /exchanges/{exchange_id}`, `GET /tags/{tag_id}`) once per candidate. A `200` confirms the ID. A `404` kills the candidate — record it as killed and go back to step 2 with a narrower query. Never pass an unverified ID to the fetch phase.

### 4. Disambiguate before proceeding

If search returns two or more plausible matches (same symbol on two chains, same name for a coin and a tag), stop and return the shortlist with one distinguishing fact per match (chain, rank, exchange count) so the user or orchestrator picks. Never pick between two live candidates by coin flip.

## Return contract

Return exactly this, nothing else:

- **items[]:** each with `asked_as` (the user's wording), `coinpaprika_id`, `kind` (coin / exchange / tag / person / contract), `name`, `symbol` (coins only), `verified` (true — every returned ID was verified with a live call).
- **killed[]:** candidate IDs that returned 404, with the query that produced them.
- **ambiguous[]:** shortlists needing a pick, with one distinguishing fact per match (or "none").
- **calls_made:** the search and verify calls run, with their HTTP status each.

## Rules

- No price calls, no OHLCV, no conclusions — that is the next phase's job.
- An ID that was not verified live is not an ID — it stays out of `items[]`.
- If the question turns out to be a request for investment advice, trading, or a wallet action, say so and stop: this skill is the wrong tool for it.
- A brief missing the user's exact wording for any item is incomplete — fix it before dispatching.
