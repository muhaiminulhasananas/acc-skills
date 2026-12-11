---
name: finance-billing-ops
description: Establish billing truth from evidence — revenue and subscription snapshots, refund and duplicate-charge diagnosis, per-seat/team-billing reality checks against the code, and pricing comparisons. Use when asked for sales/MRR figures, why a customer was charged twice, whether team billing really works as marketed, or how pricing compares. Separates revenue facts, customer impact, and product truth.
---

# Finance & Billing Operations

Billing questions fail in a predictable way: marketing copy, dashboard
numbers, and code behaviour are treated as one truth when they are three.
This workflow keeps them separate and says which source each claim came
from.

## The three ledgers

1. **Revenue fact** — what the billing system records: paid sales, active
   subscriptions, failed/incomplete checkouts, refunds, disputes,
   duplicates. Always with a timestamp; live data and a saved snapshot are
   different evidence and must be labelled as such.
2. **Customer impact** — who was affected, how, and what remediation fits.
3. **Product truth** — what the code actually enforces: checkout quantity,
   entitlement calculation, seat counting, quota stacking, self-serve
   controls. Never infer this from the pricing page.

A recommendation comes fourth, after the three ledgers, not instead of them.

## Workflow

### 1. Snapshot first
Pull the freshest billing data available and normalise it: gross vs net
(after refunds/fees), active vs trialling vs past-due, new vs expansion.
Failed payment attempts are not revenue; duplicate subscriptions are not
automatically duplicate value. State the snapshot time in the report.

### 2. Classify the incident
For a customer-specific question, classify before acting: duplicate
checkout, genuine team intent (bought twice meaning two seats), broken
self-serve controls (couldn't cancel/change plan), unmet value, or failed
payment/incomplete setup. Each class has a different correct response —
refund, convert to seats, fix the control, or no-op — and refunding first
destroys the evidence needed to tell them apart.

### 3. Verify product truth in code
When the question is "does X really work", trace the path: pricing page →
checkout session creation → webhook handling → entitlement grant → seat/quota
enforcement at usage time. "Per seat" is only true if something counts seats
and enforces the count. Check what happens on upgrade, downgrade, cancel,
and payment failure, not just purchase.

### 4. Compare pricing with current evidence
Competitor pricing from memory is stale on arrival. Fetch current pages,
note date and plan conditions (annual vs monthly, seat minimums, usage
caps), and compare like-for-like total cost for a defined customer shape.

### 5. Decide and name the gap
End with: decision (refund / preserve / convert / no-op), customer
communication needed, and the exact product gap to build or fix so the
incident class stops recurring.

## Example

"Customer charged twice, refund?" → Snapshot shows two active subscriptions,
same card, created 4 minutes apart; code review shows checkout has no
idempotency guard and entitlement grants per subscription, so they received
double quota. Classification: duplicate checkout. Decision: refund the
second, keep one subscription, gap: idempotency key on checkout + duplicate
warning. Revenue, impact, and truth each stated separately.

## Guardrails

- Do not issue refunds, cancel subscriptions, or change prices without the
  operator's explicit instruction for that action; diagnosis is not consent.
- Protect customer payment details: report amounts and states, never card
  data or unnecessary personal information.
- MRR/churn definitions vary; state the definition used with the number.

## Pitfalls

- Counting incomplete checkouts as sales, or gross as net.
- Assuming the website's team-billing claim reflects enforcement.
- Comparing a competitor's annual price to your monthly price.

## Verification gate

Report carries: snapshot timestamp and definitions, incident classification,
code-backed product truth with file/path references, decision, and named
product gap. Any claim without a source is labelled as an assumption.
