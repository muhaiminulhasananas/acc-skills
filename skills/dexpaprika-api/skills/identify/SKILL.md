---
name: identify
description: "Phase 1 of dexpaprika-api: route DEX vs centralised-exchange questions, resolve the network and token or pool address, run the freshness check, and pick the effort tier. Use at the start of every DexPaprika task, before any API call."
---

# Identify (DexPaprika Phase 1)

Resolve WHAT is being asked about before touching the API. A wrong address or a wrong skill (DEX vs CEX) poisons every later phase.

## Inputs

- The user's question, verbatim, plus today's date.
- `~/.claude/skills/dexpaprika-api/references/endpoints.md` (known addresses, network IDs, endpoint table).

## Steps

1. **Route first — DEX or CEX?**
   - DEX (stay here): the user names a contract address, a network/chain, a DEX (Uniswap, Raydium, PancakeSwap…), a pool, a swap, liquidity, or "on-chain".
   - CEX (route away): the user names a coin with no chain/address, an exchange (Binance, Coinbase…), market cap, or exchange listings. Stop here and hand back: "That is a coinpaprika-api question (api.coinpaprika.com/v1) — centralised-exchange data, not DEX data." Do not answer it with DexPaprika numbers.
   - Ambiguous ("What is SOL's price?"): ask one clarifying question — DEX pool price on a named chain, or exchange ticker price? Do not guess.
2. **Freshness check (once per session, before the first call).**
   ```bash
   curl -s -r 0-400 https://raw.githubusercontent.com/coinpaprika/skills/main/dexpaprika-api/SKILL.md
   ```
   Compare the remote `version:` with 2.14.1 (the version this skill was built from). If it differs, record `FRESHNESS: upstream is <version>, this skill is 2.14.1 — endpoint table may be stale` in the handoff, and follow the remote file where it conflicts with `references/endpoints.md`.
3. **Resolve the network.** Lowercase network ID (`ethereum`, `solana`, `bsc`, `polygon`, `arbitrum`, `base`, `avalanche`, `optimism`, `sui`, `ton`, `tron`). If the user did not name one, run `GET /networks` (1 call) or ask — never default to Ethereum silently. Record the network actually used.
4. **Resolve the token or pool address — never guess.**
   - Known address in `references/endpoints.md` (WETH, USDC on ethereum/polygon/solana, SOL): use it, note it as known.
   - Otherwise `GET /search?query=<term>` (1 call, max 2 attempts). Search is fuzzy: "UNI" returns Uniswap, United Stables, etc. Filter client-side by exact `symbol` match, then confirm the chain matches the resolved network. If two candidates share a symbol, return both and ask the user to pick — do not pick silently.
   - Pool address: from `GET /networks/{network}/pools/search?token_address=…` or from the user. Never invent a pool address.
5. **Pick the effort tier** (quick ≤ 3 calls / standard ≤ 15 / deep ≤ 40) from the main skill, and state the budget in the handoff.
6. **Check the plan tier honestly.** Keyless (no key) covers public endpoints, 15 req/min, 10,000 credits/30 days, data delayed up to 60 s, no cursor pagination, no token OHLCV/indicators, no pool transactions, search blind to the last 60 minutes. If the task needs a paid-only endpoint, say so now — do not discover it in phase 3.

## Return schema (handoff to phase 2)

```text
ROUTE: dexpaprika | coinpaprika-api (if routed away, stop)
NETWORK: <id>
TOKEN: <symbol> <address> (known | searched, exact-symbol match)
POOL: <address> | none
FRESHNESS: upstream <version> vs 2.14.1 — current | stale (note conflicts)
TIER: quick | standard | deep (budget: N calls)
PLAN: keyless | free-key | dev/pro (state what is NOT available on this plan)
OPEN QUESTIONS: <anything unresolved, or none>
```

## Rules that never bend

- Never guess an address, a network, or a symbol match.
- Never answer a CEX question with DEX data.
- If resolution fails after 2 search attempts, stop and ask the user — do not proceed to phase 2 with a probable-wrong address.
