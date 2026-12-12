---
name: agent-payment-x402
description: Add x402 machine payments to an agent or API — an agent paying 402-gated services, or an API charging agents — with orchestrator-set budgets, recipient/asset/network allowlists, human confirmation, and non-custodial wallets. Use when an agent must pay for an API or service itself, or when building a paid endpoint other agents will call.
---

# Agent Payments with x402

x402 turns HTTP `402 Payment Required` into a machine-negotiable flow: the
server answers a request with payment terms (amount, asset, network,
recipient), the client signs a payment authorization, retries with it, and
a facilitator verifies and settles. It is how an agent buys an API call the
way it calls any other tool — which is exactly why it needs hard limits.
An agent with a wallet and no policy is a liability with a signing key.

## Safety Rules (Read First)

- **Never ask for, accept, or paste private keys or seed phrases in chat,
  code, prompts, or logs.** Keys live in the orchestrator's secret store /
  environment, injected into the payment process only. If a user offers a
  key in conversation, refuse and point them to their secret manager.
- **The agent never sets its own limits.** Budgets, allowlists, and
  confirmation policy are configured by the orchestrator *before*
  delegation, through a channel the agent cannot call or modify.
- **Fail closed.** Payment tool unreachable, policy check erroring, budget
  unknown → the paid action is blocked. Never fall back to unmetered access
  or "pay anyway and reconcile later".
- **Human confirmation before first spend** in a session, naming origins,
  networks, assets, recipients, and caps in human units. Concurrent calls
  share that one decision; a decline is final for the session, not a prompt
  to re-ask per call.
- **Testnets first.** Develop on Base Sepolia / Solana devnet with the free
  testnet facilitator; move to mainnet only after adversarial policy tests
  pass (below). Keep mainnet balances small — fund the agent wallet like a
  petty-cash drawer, not a treasury.
- **Pin every payment dependency** to an exact version and verify package
  integrity. This code touches keys; an unpinned `npx -y` install is a
  supply-chain hole. Pass only the env vars the payment process needs —
  never forward the whole environment to a third-party subprocess.

## Decide Which Side You're Building

| Situation | Path |
|---|---|
| Agent pays a 402-gated API (EVM chains such as Base) | A wallet MCP server (e.g. an agent-wallet SDK) or wrap the agent's HTTP client with the upstream `@x402/fetch` / `@x402/axios` packages and register the EVM scheme |
| Agent pays on Solana or several networks | Upstream x402 client packages; register both EVM and SVM schemes and let the server's challenge choose |
| Agent pays on X Layer | The OKX Agent Payments Protocol skill/docs (the older `okx-x402-payment` name is a deprecated alias) |
| Your API charges agents | Upstream x402 server middleware for your stack (Express/Hono/Next/Fastify, Python, Go), or the OKX seller SDKs for X Layer (TypeScript/Go/Rust/Java) |

Payment packages and facilitator coverage change quickly. Fetch the current
upstream docs/examples before generating production code, and confirm a
facilitator's live network coverage at its `/supported` endpoint rather
than hardcoding claims from memory. The default `x402.org` facilitator is
testnet-only — it is not a mainnet settlement path. For mainnet, self-
facilitate, run your own facilitator, or choose a hosted one from the
maintained upstream list, in roughly that order of trust delegated.

## Buyer Side: Policy Is the Product

The server's 402 challenge names the amount, asset, network, and recipient —
all attacker-controlled if the endpoint is hostile or compromised. So the
client must validate *the challenge itself* against policy before any
signature exists. A budget compared against a number the agent passed in
proves nothing.

Enforce all of these, in code, on every call:

1. **Origin allowlist** — exact HTTPS origins approved by the orchestrator.
   Refuse redirects on payment-enabled requests; a redirect must never carry
   a payment header to an unapproved host.
2. **Network allowlist** — e.g. Base mainnet `eip155:8453`, Solana mainnet;
   reject any other chain the challenge offers.
3. **Asset allowlist** — the exact token contract/mint you intend to spend
   (e.g. USDC). A wrapped client that pays *any* asset is a hole in the
   budget. Compare EVM addresses case-insensitively; Solana base58 addresses
   are case-sensitive — never lowercase them.
4. **Recipient allowlist** — who you are willing to pay. Without it, any 402
   the agent stumbles into names its own recipient.
5. **Per-call cap** in atomic units, parsed as a big integer; reject
   negative or unparseable amounts.
6. **Session/task cap** — reserve the worst case *before* awaiting anything,
   so concurrent calls can't all pass the check; release the reservation
   only if no signed request left the process. Counting the per-call maximum
   per call over-estimates spend — it stops early, never late. That's the
   right direction to err.
7. **Rate limit** — max payments per minute/hour, so a loop can't drain the
   wallet at machine speed even within budget.

If every offered payment option fails policy, the client must refuse —
never pick the "least bad" option.

Also validate inputs to your own budget checks: `NaN`/`Infinity` slip past
`<` comparisons, and a malformed `remaining` field must block, not pass.
Check the payment tool's result for errors explicitly; a silent failure
when setting policy means no controls are active — verify, then delegate.

## Seller Side: Two Traps

**Replay / double-run.** Verification does not consume an authorization;
settlement does. The same signed payment sent several times concurrently
passes verification each time and runs your handler each time, while only
one copy settles. Nobody gets free output, but every handler side effect
(LLM call, queued job, on-chain transaction) happens per copy, and a
paid-call counter inside the handler overstates revenue. Claim each
verified authorization exactly once — atomically, in a shared durable store,
*after* verification and *before* the handler runs — and count revenue
after settlement. Decide in advance whether a claim-store outage fails
closed (refuse) or open (only if the handler is idempotent).

**Missing recipient token account (Solana).** The exact-SVM client transfers
to the recipient's canonical associated token account and never creates it.
If that account doesn't exist, settlement fails at simulation and looks like
a client bug. Provision the ATA during seller onboarding (idempotent create
instruction or CLI), and verify the *derived ATA address itself* exists —
scanning the owner's other token accounts proves nothing.

## Audit Trail

Log every payment decision: timestamp, origin, network, asset, amount,
recipient, policy outcome, and task/session ID — never keys or full signed
payloads. Review spend after the task (`list_transactions`-style query) and
alert on policy rejections; a rejection means something tried to get paid
outside the rules, which is worth a human's attention.

## Verification Gate

Before mainnet, demonstrate on testnet:

- A normal paid call succeeds end-to-end and appears in the audit log.
- Adversarial challenges produce **no signature**: amount over cap, wrong
  asset/mint, unregistered network, unlisted recipient, unapproved origin,
  redirect to another host.
- Session cap blocks the call that would exceed it, including under
  concurrent calls.
- Declining the confirmation prompt blocks all payment attempts.
- Killing the payment tool/policy service blocks paid actions (fail closed).
- Seller side: the same authorization sent 3× concurrently runs the handler
  once.

## Pitfalls

- Giving the agent a `set_policy` tool "for flexibility" — it will flex.
- Budget checks against agent-supplied amounts instead of the challenge.
- Lowercasing Solana addresses; comparing amounts as floats.
- Funding the agent wallet from the main treasury with no cap.
- Treating a facilitator's marketing page as proof of network coverage.
- Logging signed payloads or keys "for debugging".

Related: `agent-security-hardening` for trust boundaries,
`cost-aware-llm-pipeline` for spend discipline generally.

## Reference files

Load the reference that matches the sub-task; the main skill above is the map, these carry the depth.

- `references/paths-and-networks.md`
- `references/seller-implementation.md`
- `references/spending-controls-mcp.md`
- `references/worked-examples.md`

Deep dive: [references/policy-and-replay-depth.md](references/policy-and-replay-depth.md) — buyer policy enforcement, seller replay claims, facilitators.
