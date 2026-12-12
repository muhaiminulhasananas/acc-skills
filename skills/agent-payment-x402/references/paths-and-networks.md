# Choosing an x402 path: buyer, seller, networks, facilitators

x402 turns HTTP 402 into a machine-negotiable payment flow: the server
answers `402 Payment Required` with payment requirements (amount, asset,
network, recipient), the client signs a payment authorisation, retries
with proof, and a facilitator verifies/settles on-chain. Packages and
facilitator behaviour change quickly — confirm current docs before
generating production code, and pin exact versions.

## Decision tree

| Need | Recommended path |
|---|---|
| Agent pays a 402-gated API on Base / agentwallet-supported chain | `agentwallet-sdk` as an MCP payment server with strict spending policy |
| Agent pays on X Layer | OKX Agent Payments Protocol (`okx/onchainos-skills`); `okx-x402-payment` is a deprecated legacy alias |
| Agent pays on Solana or another x402 v2 network | Wrap the HTTP client with upstream `@x402/fetch` or `@x402/axios`, register EVM/SVM schemes |
| API charges agents on Solana / multiple networks (TS, Python, Go) | Upstream middleware from `x402-foundation/x402`: `@x402/express`, `@x402/hono`, `@x402/next`, `@x402/fastify` |
| TypeScript API charges agents (X Layer) | OKX Payments TypeScript seller SDK (Express/Hono/Fastify/Next.js) |
| Go API charges agents | OKX Payments Go seller SDK (Gin/Echo/`net/http`) |
| Rust API charges agents | OKX Payments Rust seller SDK (Axum) |
| Java API charges agents | OKX Payments Java seller SDK (Spring Boot 2/3, Java EE, Jakarta) |
| Python API charges agents | Upstream `x402` on PyPI (FastAPI/Flask); check whether an OKX Python seller guide exists before assuming |

## Supported networks (verify before production)

- **agentwallet-sdk**: confirm current network coverage in package docs.
  Base Sepolia is the safest development default; Base mainnet is the
  production path.
- **OKX Payments / X Layer**: seller docs target X Layer (`eip155:196`)
  with USDT0 settlement. Fetch current SDK docs before coding.
- **Upstream x402 packages**: multi-network by design — one route can
  advertise Base and Solana simultaneously and let the buyer choose. The
  packages default to the `x402.org` facilitator, which is testnet-only
  (Base Sepolia, Solana devnet) and not intended for mainnet routes.

Network identifiers are CAIP-2 strings (`eip155:8453` Base,
`eip155:84532` Base Sepolia, `eip155:196` X Layer,
`solana:EtWTRABZaYq6iMfeYKouRu166VU2xqa1` Solana devnet). Treat any
hardcoded identifier or mint address in code/docs as perishable: verify
against current protocol docs at implementation time.

## Facilitator options (seller side)

| Option | When it fits |
|---|---|
| Self-facilitate in-process | No third party in settlement; you hold keys + RPC access (upstream self-facilitation example) |
| Run your own facilitator | Same control, shared across several services |
| `x402.org` facilitator | Development/testnets; package default, zero setup, not for mainnet |
| Hosted production facilitator | Mainnet coverage without operating infrastructure (see docs.x402.org facilitator list) |

The facilitator verifies the payment authorisation and submits settlement;
it is trusted for liveness and correct verification, so production choice
is an operational decision (uptime, supported networks/assets, fees,
jurisdiction), not a default to sleepwalk into.

## Seller SDK references

OKX seller guides live in `okx/payments` (TypeScript `typescript/SELLER.md`,
Go `go/x402/SELLER.md`, Rust `rust/x402/SELLER.md`, Java `java/SELLER.md`).
Upstream packages: `@x402/fetch`, `@x402/axios` (clients);
`@x402/express|hono|next|fastify` (servers); `@x402/evm`, `@x402/svm`
(schemes). Pin exact versions (e.g. `@x402/express@2.22.0` style) and
verify package integrity — payment code is high-privilege, treat
dependency updates like shell-access changes.

Discovery: paid endpoints are indexed by bazaars/directories (CDP and
PayAI at `/discovery/resources`, Roundhouse at `/v0/endpoints` and
`services.json`, pay.sh for Solana-payable services). Listing is
marketing; it does not validate your pricing or security.

## Protocol shape (what actually happens)

1. Client requests resource without payment.
2. Server returns 402 with `accepts` list: scheme (`exact`), network,
   asset, amount (atomic units), `payTo`, timeout, extra data.
3. Client selects an acceptable option *within its policy* (see
   spending-controls reference), signs authorisation (EVM: EIP-3009-style
   transfer authorisation; SVM: partially signed transaction), retries
   with payment header.
4. Server/facilitator verifies signature, amount, recipient, expiry,
   nonce/replay; settles; returns resource + settlement receipt header.

Replay protection, expiry windows, and amount/recipient binding are
protocol-level; your job is policy (buyer) and correct route pricing +
idempotent fulfilment (seller).
