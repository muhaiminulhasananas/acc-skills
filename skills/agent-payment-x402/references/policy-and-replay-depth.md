# x402 depth: buyer policy enforcement and seller replay claims

## Detail checklist (all must be handled)

1. Path choice by side and network: agentwallet-sdk MCP (Base/multi-chain),
   OKX Agent Payments Protocol (X Layer, `eip155:196`, USDT0; legacy
   `okx-x402-payment` alias deprecated), upstream `@x402/fetch|axios`
   wrapping the agent's HTTP client (Solana + EVM), upstream middleware
   `@x402/express|hono|next|fastify`, Python `x402`, Go `go/v2`; OKX seller
   SDKs TypeScript/Go/Rust (Axum)/Java (Spring Boot 2/3, Java EE, Jakarta);
   Python seller guide availability checked, not assumed.
2. Networks verified live: Base Sepolia dev default, Base mainnet
   `eip155:8453`; upstream default facilitator `x402.org` is testnet-only
   (Base Sepolia `eip155:84532`, Solana devnet
   `solana:EtWTRABZaYq6iMfeYKouRu166VU2xqa1`, plus Stellar/Aptos/Hedera/
   XRPL testnets); Solana mainnet `solana:5eykt4UsFv8P8NJdTREpY1vzqKqZKvdp`
   needs self/hosted facilitator; confirm `/supported` before production.
3. Spending policy: per-task, per-session, allowlisted recipients, rate
   limits; set by orchestrator before delegation, never agent-callable
   (`set_policy` in orchestration/pre-task hook only).
4. Non-custodial wallets (ERC-4337 smart accounts in the MCP path); no
   pooled funds; keys in orchestrator env, never hardcoded/agent-writable.
5. MCP tools: `get_balance`, `send_payment` (address or ENS),
   `check_spending`, `list_transactions`. Pin exact versions
   (e.g. `agentwallet-sdk@6.0.0`, `@x402/fetch@2.22.0` lockstep) — key-
   managing code is supply-chain critical.
6. Explicit user confirmation before wallet checks/signing/first paid
   request; payment never hidden behind a generic tool call.
7. Buyer policy validates the **server's** challenge: network, asset,
   recipient, amount — all four, before any signature exists.
8. Origin allowlist separate from recipient/budget policy; redirects refused.
9. Session cap enforced across concurrent calls by worst-case reservation.
10. Seller: ATA exists for Solana `payTo`; handler runs once per
    authorization (replay claim); revenue counted after settlement.
11. Facilitator choice by trust delegated; discovery endpoints known.
12. Fail closed everywhere; testnets first; audit trail via transactions.

## Buyer policy in detail (upstream client)

Register schemes per family (`eip155:*` exact EVM, `solana:*` exact SVM)
and a `PaymentPolicy` filtering the server's requirements: returning an
empty list means "nothing acceptable" and the client throws instead of
signing — over-budget, wrong token, unregistered chain all fail closed.
Allowlist networks, assets, and `payTo` recipients explicitly; without a
recipient list, any 402 the agent stumbles into names its own payee.
Compare EVM addresses lowercased (case-insensitive); **never** lowercase
Solana base58 addresses (case-sensitive — a different account could slip
through). Parse amounts as `BigInt` atomic units with try/catch → reject
unparseable/negative/over-cap. Example caps: 10,000 atomic (0.01 USDC at 6
decimals) per call, 50,000 per session. Verify challenge asset mints:
Solana mainnet USDC `EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v`, devnet
`4zMMC9srt5Ri5X14GAgXhaHii3GnPAEERYPJgZJDncDU` (dev only). In exact-SVM the
facilitator is fee payer: buyer holds USDC only, no SOL needed.

The policy sees one challenge at a time, so session totals and human
confirmation live in an orchestrator-private wrapper (`payOnce` shape):
exact HTTPS origin allowlist checked before reservation/prompt/fetch/
signature (reject embedded username/password); reserve worst-case
per-call cap **before any await** so concurrent calls cannot all pass;
settlement responses carry no amount, so counting the cap per call is a
deliberate over-estimate (stops early, never late); release the reservation
only if no signed request left the process (declined prompt, rejected
challenge, free response) — once signed, it may settle, keep it counted.
Tracking fetch forces `redirect: "error"` on challenge and signed retry,
re-checks origin per request, detects `PAYMENT-SIGNATURE`/`X-PAYMENT`
headers, and fails closed on any 3xx/`redirected` response. Session
approval is one shared promise naming origins, networks, assets,
recipients, human-unit caps; concurrent calls share the decision including
decline/failure — never auto-reprompt. Human-unit formatting must match
the allowlisted assets' decimals (6 for USDC); update both together.

Adversarial policy tests: challenge demanding 5,000,000 atomic units,
different mint, unregistered chain, wrong recipient, redirecting origin —
assert none produces a signature.

## MCP budget enforcement in detail

Install before configuring (`npx` without `-y` prompts and hangs
non-interactive servers). Validate the wallet key exists before constructing
transport; forward only whitelisted env (`PATH`, `NODE_ENV`, key) to the
subprocess — never all of `process.env`. Set policy (per-task $0.50,
per-session $5.00, allowlisted recipients) and **verify** the result is not
an error before delegating; silent failure means no controls. Pre-tool
check fails closed on five distinct paths: invalid cost (NaN/Infinity
bypass `<` comparisons — check `Number.isFinite` and ≥0), transport
failure, tool error result, unparseable/missing/non-finite `remaining`,
and budget exceeded.

## Seller replay claim in detail

Verification does not consume an authorization; settlement does. One signed
payment sent concurrently several times passes verify each time and runs
the handler each time (observed: 3 concurrent copies → 3 handler runs, 1
settlement, Python seller). Side effects (LLM calls, jobs, on-chain txs)
multiply; paid-call counters inside handlers overstate revenue — count
after settlement. Claim each authorization once, after verify, before the
handler (`onAfterVerify` hook; abort → 402, handler never runs).

Claim identity by scheme: EVM EIP-3009 → network + asset + `from` + nonce
(lowercased); Permit2 → network + owner + `BigInt(nonce)` ("1", "01",
"0x1" are one authorization); SVM → SHA-256 of the signed message bytes
(not whole transaction; fee-payer signature slot is outside). Retention:
signer chooses expiry and verify does not cap it at `maxTimeoutSeconds`, so
keep the claim until expiry + 60s, minimum ~900s (over max timeout +
slowest handler), reject authorizations beyond a retention ceiling
(~366 days) rather than shortening a live claim and reopening replay.

Store: shared, durable, non-evicting, atomic conditional insert (Redis
`SET NX` with expiry, DynamoDB `PutItem` `attribute_not_exists`, Postgres
unique index). Atomicity alone does not survive reset/eviction — test that
contract. The store must not take the seller down: offline queue disabled,
bounded command queue, short connect/command timeouts (~250ms claim
timeout), error listener, background connect. Hook must **return** abort,
not throw (throwing hooks get logged and skipped → unguarded handler).
Fail-closed vs fail-open on store outage is an explicit decision: closed
keeps once-per-authorization at availability cost; open only for idempotent
handlers. A timed-out write may still land — on refusal, release a late
claim or the retry reads as replay of work that never happened. Keep the
claim when the handler errors (side effects may exist). `payment_replayed`
means presented before, not failed: clients reconcile the original request
before signing anew. Residual risk: payer invalidating funds between verify
and settle still gets one handler run; expensive routes hold funds first.

Solana ATA: client derives the canonical associated token account for
`payTo` (`findAssociatedTokenPda`, token program vs Token-2022 program
address) and never creates it; missing ATA → `transaction_simulation_failed`
at settlement. Check the derived address itself via `getAccountInfo`
(`value: null` = absent); scanning owner token accounts is not equivalent
(non-canonical auxiliary account passes while ATA is absent). Provision via
idempotent create instruction in onboarding, `spl-token create-account`, or
a funding transfer that includes creation (`--fund-recipient`); bare
`transferChecked` fails. Fresh/custodial payout wallets bite hardest.

## Facilitators, discovery, references

Least→most trust: self-facilitate in-process, run your own facilitator,
`x402.org` (testnet default), hosted production facilitator from the
maintained upstream list (includes CDP with KYT/OFAC screening, PayAI,
Corbits, Dexter, Solvador; Roundhouse separately, Base mainnet exact,
confirm `/supported`; note contributor affiliations with PayAI/Roundhouse
when weighing). Discovery: CDP/PayAI bazaar `/discovery/resources`,
Roundhouse `/v0/endpoints` + `services.json` + ERC-8004 agent reads,
pay.sh for Solana. Start buyer code from maintained upstream client
examples (fetch/axios/MCP) and seller code from server examples, not stale
snippets. Production references: x402.org spec, docs.x402.org, facilitator
list, `x402-foundation/x402` monorepo, npm `@x402` org, OKX payments +
onchainos skills + overview, agentwallet-sdk on npm (also in NVIDIA NeMo
Agent Toolkit examples). Re-verify every version, network id, mint, and URL
at implementation time.
