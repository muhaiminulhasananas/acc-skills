# Seller implementation: charging agents, traps, audit, production

## Pricing routes

Declare price per route in the middleware config; keep a single source of
truth so docs, discovery listings, and charged amounts cannot drift:

```ts
// Shape only — confirm current @x402/express API + version in docs.
import { paymentMiddleware } from "@x402/express";

app.use(paymentMiddleware(payToAddress, {
  "GET /api/data": {
    price: "$0.01",
    network: "base-sepolia",        // testnet until launch checklist passes
    config: { description: "Dataset query" },
  },
  "POST /api/report": {
    price: "$0.25",
    network: "base-sepolia",
    config: { description: "Generated report" },
  },
}, { url: facilitatorUrl }));
```

Multi-network routes advertise several `accepts` options (e.g. Base USDC
and Solana USDC) and let the buyer pick; price each option deliberately —
asset decimals and fees differ.

## Trap 1: fulfilment must be idempotent

Payment settlement and resource delivery are not atomic. If the client
pays and the connection drops, it will retry — possibly with a new
payment. Design so retries are safe: cache results by payment nonce /
request idempotency key, make POST operations idempotent, and never
charge twice for one logical request. Log settlement receipt (tx hash,
payer, amount, route) with the fulfilment record.

## Trap 2: Solana associated token account (ATA) must exist

On Solana, settlement transfers USDC to the seller's associated token
account for that mint. If the ATA does not exist, settlement fails in a
way that looks like a buyer problem. Create it during onboarding, one of:

- In code: add `getCreateAssociatedTokenIdempotentInstruction` from
  `@solana-program/token` — the idempotent variant is safe to re-run and
  deterministic.
- CLI: `spl-token create-account <MINT> --owner <PAYTO_ADDRESS>`.
- A transfer to `payTo` that includes the create instruction (wallets and
  `spl-token transfer --fund-recipient` do); a bare `transferChecked` to
  a missing ATA fails.

Verify ATA existence for every (mint, payTo) pair you advertise, on every
network, before launch and after any wallet rotation.

## Trap 3: testnet defaults reaching production

Package defaults point at testnet facilitators. Launch checklist must
explicitly confirm: facilitator URL is a production one (or self-hosted),
network ids are mainnet, `payTo` is the production wallet, prices are
intended amounts in correct atomic units, and discovery listings match.
A route that silently accepts testnet payments gives the product away.

## Verification and abuse controls (seller)

- Verify payment before fulfilment (middleware does this; custom
  implementations must check signature, amount ≥ price, recipient,
  network/asset, expiry, and nonce uniqueness).
- Rate-limit unpaid 402 responses too: challenge generation is cheap but
  not free, and enumeration of your pricing/routes is reconnaissance.
- Amounts in atomic units everywhere internally; convert only at display.
  Decimal mistakes are the classic 10^6 over/undercharge.
- Refund policy decided in advance: failed fulfilment after settlement =
  refund or credit process, with records. "Blockchain is final" is not a
  customer policy.
- Reconcile: daily comparison of settlement receipts vs fulfilment log vs
  wallet balance; investigate gaps before they compound.

## Audit trail (both sides)

Every payment records: timestamp, task/request id, payer, recipient,
amount + asset + network, route/purpose, transaction hash, policy
decision (auto-approved under cap / human-approved by whom), and outcome.
Buyer side exposes this via `list_transactions`-style tooling; seller
side via settlement logs. Retention matches financial-record policy.

## Best practices summary

- Budgets before delegation; sub-agents get slices, not fresh budgets.
- Pin dependencies exactly; verify integrity; review payment-code diffs
  like shell-access diffs. Pair with a security review.
- Fail closed on policy/facilitator outages (buyer); fail closed on
  verification errors (seller) — never fulfil on unverified payment.
- Testnets first (Base Sepolia; Solana devnet + x402.org facilitator),
  mainnet only after refusal-path and idempotency tests pass.
- Solana: fund USDC not SOL (facilitator pays fees in exact-SVM); verify
  challenge asset mint; ensure seller ATA exists.
- Hot wallet small, keys out of prompts/logs/repos, wallets separated by
  environment.

## Production reference points

- Protocol: x402.org; docs: docs.x402.org; facilitators:
  docs.x402.org/dev-tools/facilitators.
- Upstream monorepo: `x402-foundation/x402` (TypeScript, Python, Go;
  client + server examples; self-facilitation example).
- Packages: npm `@x402/*` (fetch, axios, express, hono, next, fastify,
  evm, svm); PyPI `x402`; Go `github.com/x402-foundation/x402/go/v2`.
- OKX: `okx/payments` seller SDKs (TS/Go/Rust/Java) for X Layer;
  `okx/onchainos-skills` agent payments protocol; overview at
  web3.okx.com/onchainos/dev-docs/payments/overview.
- agentwallet-sdk on npm; also integrated into NVIDIA NeMo Agent Toolkit
  examples (x402 payment tool).
- Discovery: CDP/PayAI bazaars (`/discovery/resources`), Roundhouse
  (`/v0/endpoints`, `services.json`), pay.sh (Solana-payable).

All URLs, versions, network ids, and mint addresses above must be
re-verified at implementation time; payment infrastructure evolves
faster than skill documents.

## Verification gate

Testnet end-to-end purchase succeeds; refusal cases (over-budget, wrong
asset/network/recipient, replay, expired) all refuse; seller fulfilment
idempotent under retry; ATA verified for Solana routes; facilitator and
network confirmed production-intended; audit records complete for a
sample transaction on both sides.
