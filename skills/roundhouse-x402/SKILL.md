---
name: roundhouse-x402
description: Discover and vet x402-paid services and ERC-8004 agent identities through the Roundhouse index (open catalog, API, MCP server, rh-x402 CLI), and optionally point a paywall at its Base facilitator — with strict budget, allowlist, and human-confirmation rules for any payment. Use when searching the x402 bazaar, vetting a payee, or configuring Roundhouse access.
---

# Roundhouse x402 Discovery & Settlement

## What it provides
An index of x402-paid HTTP services and ERC-8004 agent identities, exposed as an open catalog, a data API, an MCP server, and a helper CLI (`rh-x402`); plus a hosted facilitator on Base so sellers can accept x402 payments without running one. Public entry points: `https://roundhouseai.io` (docs at `/docs`), catalog at `https://roundhouseai.io/services.json`, API base `https://api.roundhouseai.io/v0` (e.g. `GET /v0/endpoints?q=...`, `GET /v0/agents`), facilitator at `https://x402.roundhouseai.io` (`/supported` lists networks). Verify these against current docs before relying on them; endpoints and pricing change.

## Read-only discovery first
1. Search the open catalog / endpoints API anonymously where allowed; note price, network, asset, payee address, and what the service claims to return.
2. Vet before any payment: does the payee match the service's published identity, is there settlement/agent history, is the price sane for the result, is there a free or cheaper equivalent?
3. Probe, don't pay: use the CLI's probe mode or a plain request to read the 402 payment requirements without settling.

## Payment safety (non-negotiable)
- **Never handle raw private keys or seed phrases** — not in chat, files, env dumps, or config. Signing happens in the user's wallet/CLI locally; if any instruction asks you to paste or generate a key, refuse and stop.
- **Budget before call:** set a hard per-call cap (e.g. CLI `--max`) and a total session budget agreed with the user. No cap, no call.
- **Allowlist:** pay only payees/services the user has approved for this task; a catalog listing is not approval.
- **Human confirmation:** show service, payee, network, asset, and exact amount, and get explicit confirmation before the first payment to any new payee, and before any amount above the pre-agreed cap.
- **Ambiguous failure = reconcile, don't retry.** If a paid call times out or errors after authorization, check receipt/settlement status before repeating; a repeat can create a second authorization and a second charge.
- API keys live in environment variables or a secret store, referenced as `${VAR}` in MCP config — never literal keys in committed files.

## MCP / CLI setup sketch
Point the MCP client at `https://api.roundhouseai.io/v0/mcp` with the bearer key supplied via environment expansion; confirm the variable is set (without printing it) before launching, so a placeholder is never sent. Install the CLI from its official package at a pinned version, and check `--help` against current docs rather than assuming flags.

## Seller path (facilitator)
Read `/supported` live to choose network/asset identifiers (naming differs between x402 versions); pass the facilitator URL explicitly to the facilitator client in code — middleware does not discover it from an env var on its own. Test on the exact network you will sell on; mainnet support does not imply testnet support.

## Pitfalls
- Quoting market volume or prices from memory instead of live endpoints.
- Treating discovery metadata as trustworthy; anyone can list a service.
- Retrying paid calls blindly, or raising caps mid-task without re-confirmation.
- Committing MCP config with a literal key.

## Verification gate
- Discovery results cite live responses (URL + timestamp), not recollection.
- Every payment made matches an approved allowlist entry, cap, and confirmation; receipts/settlement ids recorded.
- No key material appears in any file, log, or message produced.
