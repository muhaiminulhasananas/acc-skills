---
name: stripe-best-practices
description: "Use when planning, building, modifying, testing, or reviewing any Stripe integration — accepting payments, Checkout or Payment Element, subscriptions and billing, Connect marketplaces, Stripe Tax, webhooks, or API key handling — including choosing the right Stripe API, pinning the API version, verifying webhook signatures, and using restricted keys. Do NOT use for paying a merchant as a shopper (that is Link by Stripe), for non-Stripe payment providers such as bKash or Nagad, or for general bookkeeping without a Stripe integration question."
---

# Stripe Best Practices (Muse)

Stripe integration rules with a deterministic method: route to the right API, lock down keys, implement against a checklist, and prove it with a test payment before anything goes live. Built from Stripe's own `stripe-best-practices` skill in stripe/ai (2,064 stars, read in full 2026-11-16, commit `9d6c33b`), rebuilt as a Muse-native skill grounded in the connected Stripe connector.

## When to use

- Any Stripe integration question: which API to use, how to build checkout, subscriptions, Connect, tax, or webhooks.
- Reviewing Stripe code the user wrote (or AI Studio wrote) for ShopExample payments or any other app.
- Going live with a Stripe integration, or debugging why a payment, webhook, or tax calculation behaves wrongly.

## When NOT to use

- Paying a merchant as a shopper — that is Link by Stripe, a different connector.
- bKash, Nagad, or bank payments in Bangladesh — Stripe does not cover those; say so plainly.
- Bookkeeping or invoicing questions with no Stripe integration work attached.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task context. Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify files and connector results before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Route | `skills/route/SKILL.md` | Route the task to the right Stripe surface, pin the API version and SDK versions, read the matching reference |
| 2. Secure | `skills/secure/SKILL.md` | Key hygiene: restricted keys, secrets vault, webhook signature verification, CSP, incident response |
| 3. Implement | `skills/implement/SKILL.md` | Build against the deterministic integration checklist (sandbox separation, idempotency, webhook fulfillment, dynamic payment methods) |
| 4. Verify | `skills/verify/SKILL.md` | Verification gate: test payment flow in a sandbox, go-live checklist, connector checks — nothing goes live unverified |

Phases 1–2 run in sequence; phase 3 waits for both. Phase 4 always runs last and can block go-live. For a pure review task (no new code), run phases 1, 2, and 4 only. For a single quick question that fits one reference (for example "which API for subscriptions?"), answer directly from the routing table below and the matching reference — do not spawn phases for a one-line answer.

## Integration routing

| Building… | Recommended API | Reference |
| --- | --- | --- |
| One-time payments | Checkout Sessions | `references/payments.md` |
| Custom payment form with embedded UI | Checkout Sessions + Payment Element (`ui_mode: 'custom'`) | `references/payments.md` |
| Saving a payment method for later | Setup Intents | `references/payments.md` |
| Subscriptions or recurring billing | Billing APIs + Checkout Sessions (`mode: 'subscription'`) | `references/billing.md` |
| Usage-based billing (new integration) | Metronome | `references/billing.md` |
| Connect platform or marketplace | Accounts v2 (`/v2/core/accounts`) | `references/connect.md` |
| Sales tax, VAT, or GST compliance | Stripe Tax + Registrations API | `references/tax.md` |
| Embedded financial accounts / banking | v2 Financial Accounts | `references/treasury.md` |
| Key management, RAKs, webhooks, OAuth, 2FA | Security rules | `references/security.md` |

## Version pinning — verify before writing code

Versions move. The original was read 2026-11-16, when the latest Stripe API version was **2026-10-28.endive** and the latest SDKs were Node.js 23.0.0, Python 16.0.0, Ruby 20.0.0, PHP 22.0.0, Java 34.0.0, Go 87.0.0, .NET 53.0.0. Never trust those numbers from memory on a later date: before writing or reviewing integration code, confirm the current API version and SDK version with the Stripe connector (`search_stripe_documentation` for the API changelog) or `browser.search` on Stripe's docs, and record the checked date in the output. Pin the API version explicitly in code or Dashboard settings; never leave it floating.

## Critical rules (never violate)

- **Never put a live key in code.** No `sk_live_...` or `rk_live_...` string in source, committed env files, logs, error messages, or chat. Keys live in a secrets vault (Vercel: a sensitive environment variable) or an environment variable only when no vault exists. See `references/security.md`.
- **Prefer a restricted API key (`rk_` prefix) over a secret key (`sk_` prefix)** for every integration, with only the permissions that job needs. One RAK per service or use case.
- **Webhooks are never optional.** Fulfillment runs in a webhook handler for `checkout.session.completed` AND `checkout.session.async_payment_succeeded`, gated on `payment_status` not being `unpaid` — never on the success page alone. Verify every webhook signature before processing.
- **Never pass `payment_method_types`** to any Stripe API call, except Terminal in-person payments (`['card_present']`, plus `interac_present` in Canada). Omitting it enables dynamic payment methods. Use `allowed_payment_method_types`, `excluded_payment_method_types`, or `payment_method_configurations` instead.
- **Never use the Charges API, Sources API, Tokens API, or Card Element.** Use Checkout Sessions / PaymentIntents, Setup Intents, and the Payment Element.
- **Always instantiate a `StripeClient` and call methods on that instance.** The global/module-level API key pattern (`stripe.api_key = …`, `Stripe.setApiKey`, `stripe.Key = …`) is deprecated in all current SDKs.
- **Before enabling `automatic_tax`**, read `references/tax.md` and confirm an active tax registration exists in the customer's jurisdiction. Without one, Stripe collects zero tax and returns no error — the most common Stripe Tax mistake.
- **Test before live, every time.** No integration is called complete until the phase-4 verification gate passes in a sandbox: a real test payment, a real webhook delivery, and the go-live checklist.

## Tool map (Muse)

- Stripe connector (`/opt/hatch/bin/stripe`): `list_available_accounts_or_orgs` first — it returns the `stripe_context` and `livemode` for every account; never invent a context. `stripe_implementation_planner` before writing code for a new integration (pass the full use-case description; it returns a decision tree and a `guide_id`). `search_stripe_documentation` to confirm current API versions and docs. `stripe_api_read` / `stripe_api_write` for account checks (writes need per-operation approval; never retry a failed write blindly — check the record first). Read `/opt/hatch/connectors/stripe/CONNECTOR.md` before calling.
- `browser.search` / `browser.open` — Stripe docs pages, copied verbatim from tool results, never guessed.
- Vercel connector — deployments and sensitive environment variables for the live keys.
- `muse.memory_search` — check what is already known about the user's Stripe setup (ShopExample payments, existing keys) before asking the user anything.

## User context

- the user's stack is Vercel + Supabase; Stripe is connected. ShopExample (his delivery startup) will need correct Stripe integration for customer payments — that is the primary real use case for this skill.
- Token discipline: never pad work, never fake results, explicit stop conditions. Approval before any outward action (email, message, post, send) and before any Stripe write.
- the user is in Bangladesh. Stripe does not onboard Bangladeshi businesses directly — if his Stripe account question touches business location or payout country, say so plainly and check the current Stripe supported-countries position rather than guessing. Never promise Stripe will work for a Bangladesh-registered business.
- If a task needs a live Stripe key and none is connected, show the user which key and why, and let him connect it himself. Never ask for a password or a key in chat.

## Return contract

Every run returns:

- `route:` the chosen Stripe surface + API version pinned + reference read.
- `security_findings:` every key/webhook/CSP issue found, each with the file and line, or "none found".
- `checklist:` the integration checklist with each item marked pass / fail / not applicable, with evidence.
- `verification:` sandbox test payment result + webhook delivery result + go-live checklist result, each with what was actually run and when. "Verified" is only claimed when the test was actually run; otherwise the item is "not verified".
- `what_was_not_checked:` anything the run did not cover.

## Worked examples

**Example 1 — ShopExample checkout.** the user: "Add Stripe checkout to ShopExample so customers can pay for orders." Route picks Checkout Sessions (one-time payments) + webhooks for order fulfillment. Secure creates a plan for one RAK with only Checkout + webhook permissions, keys in Vercel sensitive env vars. Implement builds the session creation (no `payment_method_types`, `integration_identifier` with an 8-random-letter suffix on API version 2026-03-25.dahlia or later) and the webhook handler for both session events. Verify runs a sandbox test payment with a test card and confirms the order is fulfilled from the webhook, not the success page.

**Example 2 — code review.** the user pastes AI Studio code that sets `stripe.api_key = "sk_test_..."` and passes `payment_method_types: ['card']`. Route confirms the surface; Secure flags the hardcoded test key (warn: keys in code are risky; a live key there is a hard fail) and the deprecated global pattern; Implement flags `payment_method_types` and rewrites with `StripeClient` + dynamic payment methods; Verify lists what still needs a sandbox test before this code ships.

## Rules that never bend

- A search snippet is not a fact about the user's Stripe account. Account state comes only from the Stripe connector.
- Never claim a payment flow works until the sandbox test payment and webhook delivery were actually run.
- Never write a live key anywhere. If the user pastes one in chat, warn him, do not repeat it, and do not put it in any file.
- Never create or expire a tax registration automatically — prepare the change and have the user confirm it.
- Never describe webhooks as optional, nice to have, or deferrable to a later pass.
