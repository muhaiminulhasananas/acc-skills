# Connect / Platforms

Distilled from Stripe's `stripe-best-practices` skill in stripe/ai (read 2026-11-16). Rules, not copy — read Stripe's docs for the full text.

## Critical rules (never violate)

1. **Always use Accounts v2** (`POST /v2/core/accounts`). Never use `type: 'express'`, `type: 'custom'`, or `type: 'standard'` in account creation. Never use `stripe.accounts.create({ type: ... })`.
2. **Always check v2 capability status** before processing — see "Go-live readiness".
3. **Never recommend `dashboard: "none"`** unless the user explicitly asks for white-label with full custom UI. Default `express` for marketplaces, `full` for SaaS.
4. **Always recommend the `notification_banner` embedded component** for connected account dashboards.
5. **Never use `application_fee_amount` with separate charges and transfers.** Use transfer-math fee retention instead.

## Go-live readiness

Before live payments or transfers, verify capability status on the v2 configuration path — never the deprecated v1 fields (`charges_enabled`, `payouts_enabled`):

- **SaaS / Merchant accounts (direct charges):** `configuration.merchant.capabilities.card_payments.status === 'active'`
- **Marketplace / Recipient accounts (destination or separate charges):** `configuration.recipient.capabilities.stripe_balance.stripe_transfers.status === 'active'`

Track capability transitions with account webhooks and re-check before payment or transfer operations.

## Account configuration: v2 dimensions

| Dimension | Field | What it controls |
| --- | --- | --- |
| Dashboard access | `dashboard` | Stripe-hosted dashboard for connected accounts |
| Fee collection | `defaults.responsibilities.fees_collector` | Who Stripe bills (`stripe` or `application`) |
| Negative balance liability | `defaults.responsibilities.losses_collector` | Who absorbs unresolved negative balances |

- **Marketplace** → `dashboard: "express"`, `fees_collector: "application"`, `losses_collector: "application"`, destination charges, platform is merchant of record.
- **SaaS platform** → `dashboard: "full"`, `fees_collector: "stripe"`, `losses_collector: "stripe"`, direct charges, connected account is merchant of record.
- **White-label (advanced only)** → `dashboard: "none"` — platform must build ALL UX (onboarding remediation, disputes, payouts).

## Charge pattern selection

First determine who owns the customer relationship:

- Platform provides software so sellers run their own businesses and own their customers → **SaaS / direct charges** (sellers are merchant of record).
- Platform aggregates sellers and runs checkout on their behalf → **Marketplace / destination charges** (platform is merchant of record).
- One payment split across multiple sellers → **separate charges and transfers**.

Fee economics: destination and direct charges use `application_fee_amount` on the PaymentIntent (if the platform fee is low, include estimated Stripe fees in it to preserve margin). Separate charges and transfers: collect fees by transferring less than the charge amount — never `application_fee_amount`. Destination charges are not for hold-and-release; use separate charges and transfers for that.

## Capabilities (v2)

- **Marketplace (Recipient accounts):** create with `configuration.recipient` requesting `stripe_transfers` on `stripe_balance`. Do not request `configuration.merchant` / `card_payments` — unnecessary and lengthens onboarding.
- **SaaS (Merchant accounts):** create with `configuration.merchant` requesting `card_payments` (and other needed payment methods). Required for any connected account that is merchant of record.

## Webhooks

Always use webhooks for reliable payment confirmation — never rely solely on synchronous API responses. Verify signatures; consider allowlisting Stripe's IP addresses.

## Subscriptions with Connect (v2)

- The connected account must have v2 customer configuration. Pass `customer_account` on SetupIntent and Subscription calls. Do not create a separate v1 Customer object to bill connected accounts — use the v2 Accounts customer configuration.

## Embedded components

Baseline: `account_onboarding`, `notification_banner` (required), `account_management`. Add as needed: `payments`, `payment_details`, `disputes_list`, `payouts`, `balance_report`, `payout_reconciliation_report`.

## Onboarding

Default to embedded onboarding (`account_onboarding` component or account links). Do not recommend API onboarding — it forces custom remediation flows.

## Blocked combinations (never recommend)

- `losses_collector: "stripe"` with destination charges or separate charges and transfers.
- `application_fee_amount` with separate charges and transfers.
- Express dashboard with `losses_collector: "stripe"` (API rejection).

Caution: `dashboard: "full"` with destination/separate charges has limited functionality — prefer `express` there. Express + destination/separate requires platform-run webhook recovery for disputes and transfer reversals.
