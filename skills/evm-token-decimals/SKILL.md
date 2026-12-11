---
name: evm-token-decimals
description: Prevent silent token-decimal mismatch bugs across EVM chains — runtime decimals lookup, caching keyed by chain and contract address, exact integer/decimal math, and safe normalisation for bots, dashboards, and DeFi tools. Use when reading ERC-20 balances, pricing holdings, comparing amounts across chains, handling bridged tokens, or when a balance is off by orders of magnitude.
---

# EVM Token Decimals

A token amount on-chain is an integer count of smallest units. Turning it
into "12.5 tokens" requires that contract's `decimals()` — which varies by
token *and by chain for the same symbol*. Assuming 18 (or 6 because a
stablecoin uses 6 somewhere) produces balances wrong by orders of magnitude
with no error thrown. This is the most silent bug in token tooling.

## The rule

Query `decimals()` from the contract at runtime, cache it by
`(chain_id, token_address)`, and do all amount maths in exact types —
`Decimal` in Python, `BigInt` in TypeScript, integers in Solidity. Floats
lose precision long before they lose decimals.

```python
from decimal import Decimal

def human_balance(contract, wallet: str) -> Decimal:
    decimals = contract.functions.decimals().call()
    raw = contract.functions.balanceOf(wallet).call()
    return Decimal(raw) / Decimal(10) ** decimals
```

```ts
import { Contract, formatUnits } from 'ethers';
const token = new Contract(address, ['function decimals() view returns (uint8)',
  'function balanceOf(address) view returns (uint256)'], provider);
const [decimals, raw] = await Promise.all([token.decimals(), token.balanceOf(wallet)]);
const display = formatUnits(raw, decimals); // string, exact
```

Quick manual check: `cast call <token> "decimals()(uint8)" --rpc-url <rpc>`.

## Caching correctly

Decimals are effectively immutable per contract, so cache aggressively —
but key by chain + address, never by symbol. The same symbol on another
chain, or a bridged/wrapped variant on the same chain, is a different
contract that may use different precision. Re-query after any bridge,
wrapper, or contract migration; do not carry the old value across.

## Defensive handling

Some old or non-standard tokens revert on `decimals()` or return nonsense.
Decide the fallback explicitly (commonly 18), log it loudly with chain and
address, and surface it in data quality checks. A silent default converts a
detectable oddity into wrong money figures. Sanity-check the value too:
decimals far outside 0–24 deserve suspicion, not blind scaling.

## Normalising for comparison and pricing

Pick one internal representation and convert at the boundary: for example
scale everything to 18-decimal fixed point (WAD) for accounting, or keep
`(raw_amount, decimals)` pairs and convert only for display/pricing. In
Solidity, scaling down (decimals > 18) truncates — decide whether dust loss
is acceptable or must revert, and test it. Price maths multiplies human
amount by price in `Decimal`, rounding only at final presentation.

## Worked example

A dashboard shows a stablecoin balance 10^12 too large on one chain: the
code divided by 10^6 everywhere because that token uses 6 decimals on
mainnet, but the bridged version on this chain uses 18. Fix is not changing
the constant — it is deleting the constant, querying per contract, and
adding a regression test with two same-symbol contracts of different
decimals.

## Pitfalls

- Hardcoding `1_000_000` or `10**18` anywhere near token amounts.
- Caching by symbol, or sharing a cache across chains.
- Converting through float/`Number` for "just display" — display is where
  users catch you.
- Assuming a price feed's decimals match the token's; they are independent.

## Verification gate

Tests include at least: 6-, 8-, and 18-decimal tokens, same symbol with
different decimals on two chains, a reverting `decimals()` fallback, and a
round-trip raw → human → raw with no loss.
