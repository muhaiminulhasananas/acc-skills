---
name: llm-trading-agent-security
description: Harden an autonomous trading or treasury agent that can sign and send transactions — prompt-injection containment, hard spend limits enforced outside the model, pre-send simulation, slippage/deadline bounds, circuit breakers, and isolated hot-wallet key handling. Use when building or auditing any agent with wallet or order-placement authority. This is security engineering guidance, not financial advice.
---

# Securing an Agent That Can Move Money

A trading agent's worst bug is not a wrong answer — it is an irreversible transfer. Design as if the model will eventually be manipulated, confused, or fed hostile data, because its inputs (token names, pair labels, social feeds, webhooks, tool results) are attacker-controlled text.

**Scope:** this skill covers loss containment and execution safety. It does not recommend strategies, assets, or position sizes; those decisions and their risk belong to the operator, ideally with qualified financial advice.

## Threat model in one paragraph

Untrusted text reaches the model → model proposes a transaction → signing path executes it. Every control below sits *outside* the model's discretion: the model may propose, but deterministic code disposes. A prompt instruction like "never send more than X" is not a control.

## Layered controls

### 1. Contain untrusted input
- Tag data by origin (operator instruction vs. market/social/on-chain data) and never let data-origin text act as instruction. Token names and memos are classic injection carriers.
- Prefer structured fields (addresses validated by checksum, amounts as numbers) over free text flowing into the execution prompt.
- Pattern filters for obvious injection phrases are a tripwire for logging/alerting, not a defence to rely on.

### 2. Hard limits in code, checked before signing
Enforce all of these in the signing path, with values set by the operator and stored outside model reach:

| Limit | Why |
|---|---|
| Per-transaction cap (fiat-denominated) | Bounds a single bad/manipulated action |
| Rolling daily cap | Bounds slow drain across many small actions |
| Destination allowlist | The strongest control: funds can only go to known addresses/contracts |
| Asset/contract allowlist | Prevents swapping into a malicious look-alike token |
| Max trades per window | Rate-limits runaway loops |

```python
from decimal import Decimal

class LimitBreach(Exception): pass

def authorise(amount_usd: Decimal, destination: str, ledger) -> None:
    if destination not in ALLOWED_DESTINATIONS:
        raise LimitBreach(f"destination not allowlisted: {destination}")
    if amount_usd > MAX_SINGLE_TX_USD:
        raise LimitBreach("single-transaction cap exceeded")
    if ledger.spent_last_24h() + amount_usd > MAX_DAILY_USD:
        raise LimitBreach("daily cap exceeded")
    ledger.record(amount_usd)   # record before send; reconcile after
```

Record intent before broadcast so a crash cannot reset the counters; reconcile against chain state on restart.

### 3. Simulate, then bound the outcome
- Simulate every transaction (`eth_call`/dry-run equivalent) and abort on revert or unexpected state changes (approvals granted, balances moved elsewhere).
- Require an explicit minimum-received amount; refuse to build a swap without one. Set slippage bounds per asset volatility and a short deadline (tens of seconds, not hours) so a stuck transaction cannot execute later at a stale price.
- Cap token approvals to the exact amount needed; never grant unlimited allowance from an agent wallet.

### 4. Circuit breakers that halt, not warn
Trip conditions chosen by the operator, e.g. consecutive losses, drawdown over a window, simulation-failure rate, price-feed staleness/divergence, or invalid portfolio state. A tripped breaker stops signing and requires human reset — an agent that can reset its own breaker has no breaker. Invalid inputs (zero/negative portfolio value, missing price) halt rather than defaulting to "proceed".

### 5. Wallet and key isolation
- Dedicated hot wallet holding only session funds the operator can afford to lose; never the treasury or personal wallet. Refill deliberately, by hand.
- Keys from a secret manager or environment, never source code, prompts, logs, or tool arguments. Prefer a signing service/HSM or account-abstraction session keys with on-chain spending limits where available — limits enforced by the chain beat limits enforced by your code.
- Separate keys per environment; testnet first, always.

### 6. MEV and routing
For on-chain swaps, consider private/protected routing where appropriate, and treat public-mempool visibility as a cost. This reduces sandwich risk; it does not remove market risk.

### 7. Audit everything
Log proposals, limit checks, simulation results, and outcomes — including rejected actions — with enough detail to reconstruct why money moved. Alert a human on breaker trips, limit breaches, and allowlist violations in near-real time.

## Rollout workflow

1. Paper/testnet mode with the full control stack active; verify limits actually block oversized and non-allowlisted actions (test the block, not just the happy path).
2. Adversarial test: feed crafted token names/feeds containing instructions; confirm nothing executes outside policy.
3. Mainnet with minimal session funds and tight caps; raise caps only after a clean observation period and operator review.
4. Kill-switch drill: confirm a human can halt signing quickly and that in-flight state reconciles.

## Verification gate

- [ ] No path from model output to signing bypasses limit + allowlist + simulation checks.
- [ ] Caps and allowlists live outside model-writable state; agent cannot edit its own policy.
- [ ] Minimum-received, slippage, and deadline are mandatory fields, not defaults.
- [ ] Breaker trip halts signing and needs human reset; invalid state halts too.
- [ ] Hot wallet is isolated and minimally funded; keys absent from code/logs/prompts.
- [ ] Rejected/blocked actions are logged and alerted, not silently dropped.

## Pitfalls

- **Prompt-only guardrails** — the first successful injection owns the wallet.
- **Unlimited token approvals** granted "for convenience".
- **Counters in memory** that reset on restart, quietly restoring the daily budget.
- **Simulation without outcome bounds** — a swap can succeed and still be a terrible fill.
- **Auto-resetting breakers** or alerting without halting.
- **Reusing the treasury wallet** because moving funds is annoying — that annoyance is the control.
