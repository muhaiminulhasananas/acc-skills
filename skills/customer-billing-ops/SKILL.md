---
name: customer-billing-ops
description: Resolve real customer billing cases — duplicate subscriptions, failed renewals, refunds, cancellations, portal problems — safely via connected billing tools like Stripe, with an operator handoff. Use for support/ops billing work, not payment API design.
---

# Customer Billing Ops

Billing support is where trust is won or lost in minutes. The operator's questions are always the same: *who is this customer, what actually happened, what's the safest fix, and what do we tell them?* This skill answers in that order, using the connected billing system (Stripe or equivalent) as the source of truth — never the customer's screenshot alone, never memory.

## Guardrails

- **Verify identity before acting.** Match the requester to the account (email on file, account ID, last invoice details). Billing changes for an unverified requester are how accounts get hijacked.
- **Read before write.** Inspect customer, subscriptions, invoices, and payment methods before changing anything. Most "mystery charges" explain themselves in the event history.
- **Reversible first.** Prefer actions that can be undone (pause over cancel, credit over refund where policy allows, schedule change at period end over immediate) — but never use reversibility to dodge what the customer clearly asked for, like cancelling.
- **Money movement needs explicit authority.** Refunds, credits, and plan changes follow the business's policy and approval limits. If the case exceeds your mandate, prepare everything and escalate — don't improvise generosity or stinginess.
- **No dark patterns.** Cancellation must be as easy as signup. Retention offers are fine; obstruction, hidden flows, and guilt copy are not.
- **Leave an audit trail.** Note what was done, why, and the IDs involved, where the next operator will find it.

## Workflow

### 1. Identify the customer cleanly

Resolve to one customer record. Watch for duplicates (same person, multiple customer objects from guest checkouts or email changes) — duplicate subscriptions usually live on duplicate customers. Confirm which record holds the active subscription and payment method.

### 2. Classify the issue

- **Duplicate subscription/charge:** two active subs, overlapping invoices, or a charge after cancellation. Check creation timestamps and sources.
- **Failed renewal / dunning:** card declined, expired, or authentication required. Check retry schedule and grace period before the customer loses access.
- **Refund request:** within policy window? Partial (unused period) or full? Already refunded via bank dispute (chargeback) — refunding again double-pays.
- **Can't cancel / portal broken:** portal configuration, missing cancellation flow, or the customer is looking at the wrong account.
- **Plan confusion:** seat counts, monthly vs. yearly, proration surprises after mid-cycle changes.
- **Churn risk:** cancellation intent with a fixable cause (price, missing feature, bug). Triage the cause; don't just process the cancel or just pitch retention.

### 3. Take the safest correct action

Examples: cancel the duplicate and refund its overlapping invoice; update payment method via secure portal link (never collect card details in chat/email); apply proration credit for a mid-cycle downgrade per policy; set cancel-at-period-end when the customer wants access until paid-through date, immediate cancel + refund when they don't. Confirm amounts and effective dates from the system after acting — report what the system says, not what you intended.

### 4. Check for the product-side gap

Every billing case is also a bug report. Note the systemic cause: checkout creating duplicate customers, portal missing a flow, dunning emails landing in spam, proration unexplained at upgrade time. One line in the handoff; patterns across cases become fixes.

### 5. Operator handoff

```
Customer: [id, email] · Issue: [classification]
Found: [what the records showed, with IDs/dates/amounts]
Action taken: [exact change + system confirmation]
Customer message: [draft reply, plain language, amounts and dates explicit]
Follow-up: [watch item, product gap, or none]
```

The customer message states what happened, what was done, what happens next, and when money moves (refund timelines are bank-dependent — give the honest range).

## Analysis requests

For plan mix, conversion, or churn questions: pull subscription data, define cohorts precisely (active vs. trialing vs. past-due), state the period and definitions with the numbers, and separate revenue facts from interpretation. Seat/plan confusion in the data usually mirrors confusion in the product.

## Pitfalls

- Refunding a charge that was already disputed — check dispute status first.
- Cancelling the wrong duplicate (the one with history/seats) — compare before acting.
- Promising refund arrival dates the bank controls.
- Collecting card details outside the secure portal/checkout.
- Closing the case without the audit note; the next operator starts from zero.
