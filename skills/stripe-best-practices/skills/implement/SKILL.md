---
name: stripe-best-practices-implement
description: "Phase 3 of stripe-best-practices — build the Stripe integration against a deterministic checklist: pinned API version, sandbox/test separation, idempotency, webhook fulfillment on both session events, dynamic payment methods, and no deprecated APIs."
---

# Implement (Stripe Best Practices, Phase 3)

Build it once, against the checklist, in a sandbox. No live keys, no success-page fulfillment, no deprecated APIs.

## Inputs

- The route from phase 1 and the security plan from phase 2.
- The reference file(s) for the chosen surface, read in full in phase 1. Re-read the relevant sections before writing code.

## Steps

1. **Set up the environment.** Separate sandboxes for local development and CI — never the shared test mode sandbox for a new integration (use it only for an existing integration that depends on it, or when a required feature does not support general sandboxes). Separate keys per environment (production, staging, QA). No sandbox key ever touches live code paths.
2. **Pin the version.** Instantiate `StripeClient` with the API version pinned in phase 1. Record the pinned version in the code comment and in the return contract.
3. **Build the payment surface.**
   - Checkout Sessions for one-time payments and subscriptions (`mode: 'subscription'`); Payment Element backed by Checkout Sessions (`ui_mode: 'custom'`) for embedded UI; Setup Intents to save a payment method for later.
   - On API version `2026-03-25.dahlia` or later, pass `integration_identifier` to `checkout.sessions.create` — a custom label with a suffix of 8 random letters, for tracking checkout flows in the Dashboard.
   - Never pass `payment_method_types` (except Terminal: `['card_present']`, plus `interac_present` in Canada). For an explicit allowlist on PaymentIntents or SetupIntents, use `allowed_payment_method_types`; to exclude methods, use `excluded_payment_method_types`; to manage methods per integration, use `payment_method_configurations`.
   - Never use the Charges API, Sources API, Tokens API, or Card Element. Saving a card means Setup Intents, not Sources. Sending raw card data server-side needs proven PCI compliance — say so and stop if asked.
4. **Build the webhook handler (mandatory).** Fulfillment runs only in the handler, for both `checkout.session.completed` AND `checkout.session.async_payment_succeeded`, and only when the session's `payment_status` is not `unpaid`. Handle `checkout.session.async_payment_failed` for failures. Verify the signature before processing anything (phase 2). For subscriptions, also handle the lifecycle events (`customer.subscription.*`, `invoice.paid`, `invoice.payment_failed`) and the risk events (`charge.dispute.created`, `charge.refunded`, `radar.early_fraud_warning.created`). Subscribe only to events the integration acts on. Resolve events through Stripe's object graph to the first-class resource, not through metadata by default.
5. **Make every write idempotent.** Pass an `Idempotency-Key` on every mutating call that the integration retries (session creation, PaymentIntent creation, refunds). Record the key strategy: one key per logical operation, reused on retry, never reused for a different operation. Never retry a failed or timed-out Stripe write blindly — check the record or operation status first, because the first attempt may have succeeded.
6. **Handle tax only through the tax reference.** If `automatic_tax` is enabled, confirm the active registration in the customer's jurisdiction first (phase 1 / `references/tax.md`). Set `tax_code` on each Product and `tax_behavior` on each Price at catalog creation time, not afterwards. Never enable `automatic_tax` alongside manual `tax_rates` on the same object.
7. **For Connect (if routed there):** Accounts v2 only, capability status checked on the v2 configuration path before processing live payments (`configuration.merchant.capabilities.card_payments.status === 'active'` for SaaS/direct charges; `configuration.recipient.capabilities.stripe_balance.stripe_transfers.status === 'active'` for marketplace/recipient accounts). Never `charges_enabled` / `payouts_enabled`. Fee rules: `application_fee_amount` for destination and direct charges only — never with separate charges and transfers (collect fees there by transferring less than the charge amount). Default dashboard `express` for marketplaces, `full` for SaaS; `none` only on an explicit white-label request. Always recommend the `notification_banner` embedded component.
8. **Write the code, then self-review it against the checklist below before handing it on.** Fix every fail in this phase; do not pass known fails to verify.

## Integration checklist

Each item is marked pass / fail / not applicable, with evidence (file + line, or the exact call):

- [ ] API version pinned; `StripeClient` instantiated (no global key pattern)
- [ ] No `payment_method_types` outside Terminal
- [ ] No Charges / Sources / Tokens API; no Card Element
- [ ] Sandbox-only keys in dev/CI; live keys only in the vault
- [ ] Idempotency keys on retried mutating calls
- [ ] Webhook handler exists, verifies signatures, handles both session events gated on `payment_status`, handles async failure
- [ ] Subscription lifecycle + risk events handled (if subscriptions)
- [ ] Tax: registration confirmed before `automatic_tax`; `tax_code` / `tax_behavior` set at catalog creation (if tax applies)
- [ ] Connect: v2 accounts, capability status checked, fee pattern correct (if Connect)
- [ ] No key values in code, logs, or error messages

## Return contract

Return to the coordinator:

- `files:` every file written or changed, with path.
- `checklist:` the full checklist above, each item pass / fail / not applicable with evidence.
- `known_fails:` any checklist item still failing, with the reason and what it needs.
- `test_notes:` what the verify phase must run (test card, sandbox, webhook endpoint).

## Rules

- Never write a live key into code, a test, or an example. Test keys only in sandbox code, and only from environment variables.
- Never call the integration complete in this phase — only the verify phase can do that.
- If a requirement cannot be built with the routed API, say so and re-route in phase 1 rather than bending a deprecated API into shape.
