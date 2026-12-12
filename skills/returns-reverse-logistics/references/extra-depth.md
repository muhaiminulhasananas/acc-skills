# Extra depth: refund operations, data, policy design

## Refund mechanics and timing
Refund to the original payment method wherever possible: it is the
strongest receipt-fraud control, satisfies card-network rules, and keeps
tax accounting clean. Store credit/exchange for gift returns and
no-receipt cases per policy. Partial refunds itemise: item price paid,
tax adjustment, restocking fee (only if disclosed pre-purchase or agreed),
return shipping deduction (only where policy/law allows). Processing
clocks: inspection-to-refund decision <48 h target; bank posting time is
outside your control — say so in the confirmation with the ARN/reference
where available so customers can trace it. Chargeback + return in flight
simultaneously: halt, coordinate with payments, never refund twice.

## Reason codes and root-cause data
Every return carries a structured reason code (defective, wrong item,
damaged in transit, size/fit, changed mind, late delivery, quality below
expectation) plus free text. Reason-code Pareto by SKU drives fixes
upstream: sizing-chart errors, packaging failures, misleading photos,
carrier damage lanes. A returns operation that only processes units and
never feeds reason data to merchandising/quality is paying for the same
returns forever. Track return rate by SKU/channel/cohort, not only in
aggregate; a 12% category rate hiding a 45% SKU is the actionable signal.

## Policy design trade-offs
Generous windows raise conversion and return volume; strict windows do
the reverse. Decide with numbers: conversion lift, return-rate change,
disposition recovery, support cost, repeat-purchase rate of returners vs
non-returners. Free return shipping is a pricing decision, not a courtesy.
Category-differentiate: hygiene/sealed goods, final-sale, and
made-to-order restrictions must be disclosed before purchase to be
enforceable and fair. Publish the policy in plain language with the
exception path visible; hidden policies convert returns into chargebacks
and regulator complaints.

## Reverse-logistics network choices
Centralised returns centre: consistent grading, refurbishment capability,
liquidation scale; cost is shipping time and double-handling. Store-based
processing: fast restock of Grade A, customer convenience; grading
consistency and fraud control are weaker. Hybrid: stores accept and
triage (A restock locally, B–D to centre), high-value electronics always
to centre for serial/functional verification. Carrier/drop-off network
choice prices convenience against loss/damage in transit and inspection
delay — refund-on-scan (before inspection) is a trust decision that fraud
scoring should gate by value and account history.

## Worked example: bracketing economics
Apparel order: 3 sizes, 2 returned Grade A with tags. Costs: outbound
shipping subsidy, return label, inspection minutes, repackaging; recovery:
full restock margin on returned units. Net cost per bracketed order is
small if Grade A rate is high — the fix is fit information (size guides,
model measurements, fit predictor) reducing bracket rate, not punishing
customers whose behaviour your sizing inconsistency caused. Measure
bracket rate by SKU; SKUs with extreme rates have a sizing or description
defect. Contrast wardrobing: Grade B/C condition, event-timed, tags
reattached — condition enforcement and scoring, not fit tools.

## Seasonal and surge operations
Post-holiday surge planning: temporary inspection capacity, grading
calibration for temps (audit agreement rate daily during surge), extended
windows communicated before purchase deadlines, liquidation channels
booked before the wave arrives. Surge is when fraud attempts and grading
errors both peak; sampling audits of grades and fraud-score overrides
protect margin when speed pressure is highest.
