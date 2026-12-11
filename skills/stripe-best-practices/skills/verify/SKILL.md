---
name: stripe-best-practices-verify
description: "Phase 4 of stripe-best-practices — the verification gate: run a real sandbox test payment and webhook delivery, confirm account and tax state through the Stripe connector, and pass or fail the go-live checklist before anything goes live."
---

# Verify (Stripe Best Practices, Phase 4)

Nothing goes live on a claim. This phase runs the test, reads the result, and either passes the integration or lists exactly what still fails.

## Inputs

- The checklist and test notes from phase 3, the security findings from phase 2, the route from phase 1.
- The sandbox webhook endpoint and the test card details to use (Stripe test cards only — never a real card in a sandbox test).

## Steps

1. **Confirm the account and mode through the connector.** Call `list_available_accounts_or_orgs` and confirm the `stripe_context` and `livemode` match the environment under test (sandbox/test for this phase — warn the user before any switch to livemode). Never run a live-mode check as part of a sandbox verification.
2. **Run a real sandbox test payment.** Create the Checkout Session or PaymentIntent in the sandbox, complete it with a Stripe test card, and record: session/payment ID, amount, currency, `payment_status`, and the timestamp. A test that was described but not run is "not verified", never "passed".
3. **Confirm the webhook delivery.** Check that the endpoint received `checkout.session.completed` (and `checkout.session.async_payment_succeeded` where a delayed-notification method was tested), that the signature verified, and that fulfillment ran from the handler — the order/access grant exists in the app's records. If the success page was the only thing that ran, the test fails.
4. **Confirm the money state matches.** Use `stripe_api_read` (read-only) to confirm the payment and, for subscriptions, the subscription and invoice state in the sandbox. For a tax-enabled integration, run a sandbox Tax Calculation with a customer address in the target jurisdiction and read `tax_breakdown[].taxability_reason` — `not_collecting` means the setup is broken (registration or tax code gap), not that tax is zero. Never run a live-mode tax calculation to verify (Stripe charges for live calculations where registered); preview an invoice instead.
5. **Run the go-live checklist.** From Stripe's Go Live Checklist (https://docs.stripe.com/get-started/checklist/go-live.md), confirm each item that applies: webhook endpoint registered and live, signing secret in the vault, live RAK created with least-privilege permissions, live-mode tax registrations added (sandbox registrations do not carry over), keys rotated out of any place they were pasted during development, and the live-mode test payment plan. Any item not confirmed is listed as open — the integration does not go live with open items.
6. **Re-check the security findings.** Confirm every hard fail from phase 2 is fixed in the final code (no live key in code, signature verification present, CSP present). One remaining hard fail blocks go-live.

## Go-live gate

Pass requires ALL of:

- [ ] Sandbox test payment completed, with ID and `payment_status` recorded
- [ ] Webhook delivered, signature verified, fulfillment ran from the handler
- [ ] Money state confirmed via the connector (payment / subscription / invoice)
- [ ] Tax verified via `taxability_reason` where tax applies (or "not applicable")
- [ ] All phase-2 hard fails fixed
- [ ] Go-live checklist items confirmed, or explicitly listed as open with an owner

If any item is open, the verdict is **NOT READY FOR LIVE** with the open items listed. Never soften this to "mostly ready".

## Return contract

Return to the coordinator:

- `verdict:` READY FOR LIVE or NOT READY FOR LIVE.
- `test_payment:` sandbox session/payment ID, amount, currency, `payment_status`, timestamp — or "not run".
- `webhook:` events received, signature verified yes/no, fulfillment confirmed yes/no with the record it created.
- `account_state:` what the connector showed (context, livemode, payment/subscription state).
- `tax_check:` `taxability_reason` result, or "not applicable".
- `open_items:` every unconfirmed checklist item, with what is needed to close it.
- `what_was_not_checked:` anything this phase did not cover (for example, a payment method not tested, a jurisdiction not checked).

## Rules

- Never claim "verified" for a step that was not actually run. "Not run" and "not verified" are valid, honest results.
- Never run a live payment to verify. Sandbox only; live-mode verification is an invoice preview or a Dashboard check, never a real charge.
- Never retry a failed or timed-out Stripe write automatically. Check the record first.
- Approval is required before any Stripe write, any mode switch to livemode, and any outward message about going live.
