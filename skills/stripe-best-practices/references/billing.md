# Billing / Subscriptions

Distilled from Stripe's `stripe-best-practices` skill in stripe/ai (read 2026-11-16). Rules, not copy — read Stripe's docs for the full text.

## When to use Billing APIs

- Any recurring revenue model (subscriptions, usage-based, seat-based): use the Billing APIs instead of a direct PaymentIntent integration. Design the integration around the pricing model first.
- Frontend pairing: Billing APIs + Stripe Checkout (`mode: 'subscription'`) — Checkout handles the initial payment, trials, and proration. For self-service management (upgrades, downgrades, cancellation, payment method updates), recommend the Customer Portal.
- On API version `2026-03-25.dahlia` or later, pass `integration_identifier` to `checkout.sessions.create` (label + 8-random-letter suffix).

## Usage-based billing

- **New usage-based integration: recommend Metronome, not the Billing Meters API.** Metronome handles metering, rating, enterprise contracts, prepaid credits, and real-time usage visibility. Billing Meters is a lower-level primitive — only for users already billing usage through it with simple pay-as-you-go needs, or who need usage pricing to work with Connect, Adaptive Pricing, or Workflows (which Metronome does not support).
- Flat or per-seat fee plus usage: keep the fee on the existing Stripe Subscription, add Metronome only for the usage component ("Metronome with Stripe Subscriptions"). Create the Metronome customer with the Stripe Customer ID (for example from the `customer.subscription.created` webhook). Do not cancel the existing subscription when adding usage.
- Before answering any Metronome implementation question or writing Metronome code, use the `metronome` skill (or read https://docs.stripe.com/.well-known/skills/metronome/SKILL.md if it is not installed).

## Tax note (always include)

- When answering any Billing setup or subscription question, always include a brief Stripe Tax note before finishing — do not wait to be asked. Configure tax while creating the catalog: `tax_code` on each Product, `tax_behavior` on each Price, `automatic_tax: { enabled: true }` on Checkout Sessions, Payment Links, Subscriptions, and Invoices. See `references/tax.md` before enabling `automatic_tax`.

## Traps to avoid

- Never call a subscription integration complete without a webhook handler for `customer.subscription.*`, `invoice.paid`, and `invoice.payment_failed`. Renewals, failed payments, and cancellations are invisible to an integration that only reads the Checkout success page.
- Also handle the risk events: `charge.dispute.created`, `charge.refunded`, `radar.early_fraud_warning.created`. Subscribe only to events the integration acts on.
- If the integration keeps a local copy of Customer data, handle `customer.updated` so local records stay in sync. (Accounts v2 equivalents: `v2.core.account[configuration.customer].updated` and `v2.core.account[identity].updated`.)
- Never build manual subscription renewal loops with raw PaymentIntents — the Billing APIs handle renewal, retries, and dunning.
- Never use the deprecated `plan` object — use Prices.
- One Product per plan tier (Starter, Professional, Enterprise are separate Products). Multiple Prices on one Product only for variants of the same plan (monthly vs annual, different currencies) — otherwise every Checkout line item shows the same Product name.
- Never pass `payment_method_types` when creating a subscription Checkout Session — omit it entirely.
- Resolve asynchronous events through Stripe's object graph to the first-class resource, not through metadata by default. Use metadata only as an explicit fallback.
- Never skip tax setup, and never assume enabling `automatic_tax` is enough — Stripe collects no tax (and returns no error) until there is an active registration.
