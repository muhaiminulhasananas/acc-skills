---
name: query
description: "Phase 2 of dexpaprika-api: run the DexPaprika REST calls with curl, handle pagination, plan gates and HTTP errors, and save raw JSON responses to disk. Use after identify has resolved the network and addresses, before any analysis."
---

# Query (DexPaprika Phase 2)

Fetch the data. Nothing here interprets it — that is phase 3. Every call is saved raw so analysis can be re-checked.

## Inputs

- Phase 1 handoff (network, token/pool address, tier budget, plan).
- `~/.claude/skills/dexpaprika-api/references/endpoints.md` (endpoint table, error table, removed endpoints).

## Method

1. **Health check first (1 call, counts toward budget):** `curl -s "https://api.dexpaprika.com/stats"` — expect HTTP 200. If it fails, stop and report the API as unreachable rather than guessing at data.
2. **Base URL by plan.** Keyless and free key: `https://api.dexpaprika.com`. Dev/Pro/Enterprise key: `https://api-pro.dexpaprika.com`. A free key sent to `api-pro` returns 403; a key sent to the free host with a typo is silently ignored (200 with keyless-tier data) — always read the `x-api-plan` response header (`keyless`, `free`, `dev`, `pro`) and record it.
3. **Call pattern.** `curl -s -m 20 "<url>"` piped to `jq` only for display; always save the raw body first:
   ```bash
   curl -s -m 20 "https://api.dexpaprika.com/networks/ethereum/tokens/0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2" -o ~/workspace/research/dexpaprika/<slug>/token.json -w "HTTP:%{http_code} plan:%header{x-api-plan}\n"
   ```
   Save every response under `~/workspace/research/dexpaprika/<slug>/` with a descriptive filename, where `<slug>` is `<network>-<symbol>-<YYYY-MM-DD>` (e.g. `ethereum-WETH-2026-11-16`). Record the UTC fetch time of each call.
4. **Endpoint selection — use only the current `/search` endpoints.** The removed endpoints return HTTP 410 and must never be called: `/networks/{network}/pools`, `/pools`, `/networks/{network}/pools/filter`, `/networks/{network}/tokens/filter`, `/networks/{network}/tokens/top`, `/networks/{network}/tokens/{token_address}/pools`, `/networks/{network}/dexes/{dex}/pools`. Their replacements are in `references/endpoints.md` (e.g. DEX pools are now `GET /networks/{network}/pools/search?dex_name={dex_id}` — `dex_id` like `uniswap_v3`, matched case-insensitively, never the display name `Uniswap V3`, which returns 200 with empty results).
5. **Pagination.** `/search` endpoints are cursor-based: rows under `results`, `has_next_page` / `next_cursor`. Keyless requests cannot page — sending `cursor` keyless returns 403 `plan_required` (treat as "needs a free key", never retry). `/networks/{network}/dexes` is page-based (`page=1`, 1-indexed, max 1000 pages). `limit` defaults to 50, max 100 on search endpoints.
6. **Batch prices.** `GET /networks/{network}/multi/prices?tokens={addr1},{addr2}` returns an **array**, not a keyed object, max 10 tokens, one credit per token.

## Error handling (stop conditions)

| HTTP | Meaning | Action |
|---|---|---|
| 200 | OK — but verify the body is not an empty `results` caused by a trap (see below) | Proceed |
| 400 | Bad params (e.g. short-window `order_by` on token search) | Fix the param once; if it still 400s, report and stop that endpoint |
| 401 | Key present and rejected | Stop; the key is wrong — never retry with the same key, never ask the user to paste a new one in chat |
| 402 | Credit allowance spent | Stop — retrying does not help |
| 403 `plan_required` / `wrong_host` | Paid-only endpoint, or key on the wrong host | Stop that endpoint; fall back to the pool endpoint on the busiest pool |
| 404 | Not found | Stop; the address/network is wrong — return to phase 1, do not guess another |
| 410 | Endpoint removed | Stop; use the `replacement` named in the body |
| 429 | Rate limited | Wait `Retry-After` seconds, retry once; second 429 ends the run |
| 500 | Server error | Retry once after 60 s; then stop and report |

## Silent-ignore traps — verify every result before handing it on

- A misspelled filter name is **ignored, not rejected**: a typo looks like a 200 with a full result set. Compare against an unfiltered baseline when a filter matters.
- Cross-network `GET /pools/search` **silently ignores** `token_address`. Pools for a token need the per-network search.
- Repeating `token_address` uses only one value (not guaranteed which).
- `dex_name` with a display name returns 200 with empty `results` — empty does not mean "no pools".
- Search runs an hour behind on free tiers: pools/tokens created in the last 60 minutes are invisible, with no error. An empty `results` for a brand-new token is expected, not proof it does not exist.
- URL paths use `network` and `token_address`; JSON responses return `chain` and `id` for the same values. Map them, do not treat them as different things.

## Return schema (handoff to phase 3)

```text
CALLS MADE: <n> / <budget> — list each: endpoint, HTTP status, x-api-plan, UTC time, saved file
KEY FIGURES (raw, uninterrupted): <endpoint> -> <fields seen, with values>
ERRORS / FALLBACKS: <each error and what was done, or none>
TRAP CHECKS: <baseline comparison done? empty-results explained?>
OPEN: <anything not fetched and why>
```

## Rules that never bend

- Never call a removed (410) endpoint.
- Never present a 200 with empty `results` as a finding without checking the traps above.
- Never exceed the tier budget. Never retry a 402 or a 403 `plan_required`.
- No API key in any command, file or handoff except as the env var `$DEXPAPRIKA_API_KEY` in the header — and only if the user supplied it through a secure route.
