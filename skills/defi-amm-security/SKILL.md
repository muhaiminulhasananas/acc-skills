---
name: defi-amm-security
description: Audit and harden Solidity AMM, liquidity-pool, and swap contracts — reentrancy, share-inflation/donation attacks, oracle manipulation, slippage and deadline checks, reserve math, and admin controls. Use when writing or reviewing AMM/pool/swap code before deployment.
---

# DeFi AMM Security

AMM bugs are rarely exotic; they are the same handful of accounting mistakes made under adversarial conditions. Review every value-moving path as if the counterparty is a contract written specifically to break it — because eventually one will be.

## Threat model first

List, per entrypoint: who can call it, what assets move, what state it trusts (reserves, balances, oracle, `msg.sender` being an EOA), and what an attacker gains by reordering, splitting, or repeating the call inside one block or one transaction (flash loans make "needs lots of capital" a non-defence).

## Core checks

**Reentrancy & ordering.** Follow checks-effects-interactions: validate, update internal accounting, then make external calls. Add a reentrancy guard on value-moving entrypoints anyway — defence in depth, since token hooks (ERC-777-style callbacks, fee-on-transfer tokens) create reentry paths you did not design. Consider cross-function reentry: a guard on `withdraw` alone doesn't help if `swap` reads stale state mid-withdrawal.

**Share accounting / donation attacks.** Never price shares off raw `balanceOf(address(this))` — anyone can donate tokens to inflate the share price and steal from the next depositor (first-depositor inflation). Track internal reserve accounting, seed initial liquidity or burn a minimum liquidity amount, and consider virtual shares/assets offsets. Measure actual received amounts (`balanceAfter - balanceBefore`) for fee-on-transfer tokens instead of trusting the requested amount.

**Oracle manipulation.** Spot price from a pool you can move in the same transaction is not a price, it's an invitation. Use TWAP over a meaningful window, a robust external feed with staleness/heartbeat checks, or both with a sanity bound between them. Test: can a flash-loaned trade move your price enough to profit after fees?

**Slippage & deadlines.** Every swap path takes caller-specified `amountOutMin` and `deadline` and enforces both. A router default of zero minimum output converts MEV extraction into a feature.

**Integer math.** Reserve math multiplies large numbers: use `mulDiv`-style full-precision helpers instead of naive `a * b / c`. Decide rounding direction deliberately — round in the pool's favour on deposits/withdrawals, and prove rounding can't be farmed by repeated dust operations. Check decimal mismatches between paired tokens explicitly.

**Token assumptions.** Use SafeERC20-style wrappers (some tokens don't return bool), handle tokens that revert on zero transfers, and decide explicitly whether rebasing/fee tokens are supported or rejected — "untested" means broken.

**Admin surface.** Gate every privileged function, use two-step ownership transfer, timelock or multisig for parameter changes that move value (fees, oracle, pause), and emit events for all of them. An emergency pause must exist, be tested, and not itself be a rug vector (pausing withdrawals forever is one).

## Workflow

1. Map entrypoints and asset flows; mark every external call.
2. Walk the checks above per entrypoint; write the attack as a test before fixing it.
3. Run static analysis (e.g. Slither) and triage every finding in writing — suppressed findings need reasons.
4. Fuzz/invariant-test the accounting identities: reserves ≥ claims, share price monotonicity absent losses, `k` non-decreasing after swaps net of fees, no free withdrawal.
5. Simulate adversarial sequences: donate-then-deposit, flash-loan price push, sandwich around a victim swap, reenter via token callback.

## Verification gate

- Invariant suite passes at high fuzz runs; known-attack tests fail on the old code and pass (i.e. attack reverts/profits zero) on the new.
- Pause, ownership transfer, and fee-change paths exercised in tests.
- No entrypoint moves value without slippage/deadline or an explicit documented reason.
- Findings list closed or accepted in writing by the owner.

## Pitfalls

Trusting `msg.sender` to be human · pricing from spot reserves · assuming 18 decimals · forgetting the second token leg can reenter · admin keys as a single hot EOA · "audited pattern" copied without its preconditions.

## Reference files

- `references/patterns-and-audit-runbook.md` — hardened Solidity patterns, TWAP/slippage/math/admin specifics, audit tools and checklist.
