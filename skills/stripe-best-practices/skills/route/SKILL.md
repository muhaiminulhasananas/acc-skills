---
name: stripe-best-practices-route
description: Phase 1 of stripe-best-practices — route the task to the right Stripe API surface, pin the API version and SDK versions from live Stripe docs, and read the matching reference before any code is written or reviewed.
---

# Route (Stripe Best Practices, Phase 1)

Pick the right Stripe surface first. Most Stripe integration mistakes are routing mistakes made before any code exists.

## Inputs

- The user's task in full: what they sell, payment model (one-time / subscription / usage-based / marketplace), platform (web / mobile / in-person / payment links), and tech stack.
- Today's date. Versions move; the date stamps every version claim.

## Steps

1. **Ask for the missing business facts before choosing.** If the task does not state what is sold, the payment model, or the platform, ask exactly those questions and stop — do not guess a surface. One round of questions, then proceed with what the user answers.
2. **Route with the main skill's routing table.** Map the task to one row: Checkout Sessions, Payment Element, Setup Intents, Billing APIs, Metronome, Accounts v2, Stripe Tax, or v2 Financial Accounts. Record the chosen surface and one sentence saying why the other surfaces were rejected.
3. **Confirm the current API version and SDK versions.** Use the Stripe connector's `search_stripe_documentation` for the API changelog, or `browser.search` on Stripe's docs. Never reuse a version number from memory or from the main skill file without checking it today. Record the version checked and the date.
4. **Read the matching reference file in full** from `~/.claude/skills/stripe-best-practices/references/` before writing or reviewing anything. If the task spans two domains (for example subscriptions + tax), read both references.
5. **Check the user's existing Stripe state.** Run `muse.memory_search` for what is already known about the user's Stripe setup. If the task needs live account facts (account mode, existing products, tax settings), call the Stripe connector: `list_available_accounts_or_orgs` first for the `stripe_context` and `livemode`, then the read tool that fits. Never invent a `stripe_context`. Never claim account state from a web search.
6. **For a new integration, call `stripe_implementation_planner` before writing code.** Pass the full use-case description as `message` with the `stripe_context` and `livemode` from step 5. Keep the returned `guide_id` for follow-up calls in the same run; never fabricate or reuse a `guide_id` from another session.

## Routing decisions this phase owns

- Checkout Sessions vs PaymentIntents: Checkout Sessions for on-session payments; PaymentIntents only for off-session payments or when checkout state must be modelled independently.
- Payment Element backed by Checkout Sessions (`ui_mode: 'custom'`) over a raw PaymentIntent where possible. Never the legacy Card Element; if the user asks for it, advise migrating to the Payment Element.
- Usage-based billing: Metronome for any new integration — not the Billing Meters API — except the narrow cases in `references/billing.md`.
- Connect: Accounts v2 only. Never `type: 'express'`, `type: 'custom'`, or `type: 'standard'` in account creation.
- Tax: if the task enables `automatic_tax` or mentions tax at all, the tax reference is mandatory reading before implementation starts.

## Return contract

Return to the coordinator:

- `route:` chosen surface + one-line reason + rejected alternatives.
- `api_version:` pinned version + SDK version for the stack + date checked + source used.
- `reference_read:` which reference file(s) were read, in full.
- `account:` `stripe_context` used (or "none — no account check needed") + `livemode` + what the account check showed.
- `planner:` `guide_id` returned, or "not called — reason".
- `open_questions:` business facts still missing, if any.

## Rules

- Never route from a guess about what the user sells. Ask once, then route.
- Never write or review integration code in this phase — routing only.
- A version number without a check date is unverified. Say so.
