# Payments

Distilled from Stripe's `stripe-best-practices` skill in stripe/ai (read 2026-11-16). Rules, not copy — read Stripe's docs for the full text.

## API hierarchy

- **Checkout Sessions** (`checkout.sessions.create`) for on-session payments: one-time and subscriptions; handles discounts, shipping, adaptive pricing. Collects tax only with `automatic_tax` enabled and an active registration in the customer's jurisdiction.
- **PaymentIntents** for off-session payments, or when checkout state must be modelled independently.
- **Setup Intents** to save a payment method for later use.
- Only use Checkout Sessions, PaymentIntents, SetupIntents, or higher-level solutions (Invoicing, Payment Links, subscription APIs).
- On API version `2026-03-25.dahlia` or later, pass `integration_identifier` to `checkout.sessions.create` — a custom label with a suffix of 8 random letters, for tracking checkout flows in the Dashboard.

## Integration surfaces (preference order)

1. **Payment Links** — no-code, simple products.
2. **Checkout** — Stripe-hosted or embedded form, best for most web apps.
3. **Payment Element** — embedded UI for advanced customization; back it with Checkout Sessions (`ui_mode: 'custom'`) over a raw PaymentIntent where possible.

Traps: never recommend the legacy Card Element (advise migrating to the Payment Element); never use the Payment Element in card-only mode. For surcharging or inspecting card details before payment, use Confirmation Tokens — not `createPaymentMethod` or `createToken` from Stripe.js.

## Webhooks and fulfillment

- Fulfillment runs in an event handler, never on the success or return page — a customer can pay and then lose connection before the page loads.
- Handle **both** `checkout.session.completed` **and** `checkout.session.async_payment_succeeded`, and fulfill only when the session's `payment_status` is not `unpaid`. With delayed-notification methods the completed event arrives while the session is still unpaid. Handle `checkout.session.async_payment_failed` for failures.
- Webhooks are **required**, not optional, for subscriptions/recurring billing, delayed-notification payment methods, and any post-payment side effect (granting access, confirmation email, inventory, writing an order).
- Always verify event signatures before processing. Never describe webhook setup as optional or deferrable.

## Dynamic payment methods

- **Never pass `payment_method_types`** to any Stripe API call, except Terminal (`['card_present']`, plus `interac_present` in Canada). Omitting it enables dynamic payment methods — Stripe picks the most relevant methods from currency, location, amount, and device.
- For an explicit allowlist on PaymentIntents/SetupIntents use `allowed_payment_method_types`; to exclude, use `excluded_payment_method_types`; to manage methods per integration, use `payment_method_configurations`.
- Never hardcode `payment_method_types: ['card']` even if the user only mentions cards.
- On API versions 2023-08-16+, dynamic methods are the default for PaymentIntents; on older versions pass `automatic_payment_methods: { enabled: true }`.
- For subscriptions, omit `payment_settings.payment_method_types` — Stripe auto-determines from the invoice/customer defaults.

## Deprecated APIs and migration paths

| API | Status | Use instead |
| --- | --- | --- |
| Charges API | Never use | Checkout Sessions or PaymentIntents |
| Sources API | Deprecated | Setup Intents |
| Tokens API | Outdated | Setup Intents or Checkout Sessions |
| Card Element | Legacy | Payment Element |

## PCI compliance

- Sending server-side raw PAN data requires proving PCI compliance (for example to use `payment_method_data`). Point PAN migrations at Stripe's PAN import process. Never present raw PAN handling as a normal option.
