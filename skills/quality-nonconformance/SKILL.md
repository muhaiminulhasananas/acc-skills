---
name: quality-nonconformance
description: Quality and non-conformance management in regulated manufacturing — NCR lifecycle and disposition, root-cause methods (5-Why, Ishikawa, fault tree, 8D), CAPA with effectiveness checks, SPC interpretation, AQL sampling, and supplier quality escalation. Use when investigating non-conformances, running CAPA, reading SPC data, or handling supplier quality issues.
---

# Quality & Non-Conformance

Regulated manufacturing quality work (medical devices, automotive, aerospace,
general ISO 9001) answers three questions in order: is anyone at risk, how
wide is the suspect population, and what prevents recurrence? Forms differ by
regime; that logic does not. Deep material: [references/ncr-capa-spc.md](references/ncr-capa-spc.md)
(lifecycle detail, RCA, CAPA, SPC/AQL maths, supplier escalation, templates,
metrics) and [references/edge-cases.md](references/edge-cases.md) (worked cases).

## When to use
Incoming/in-process/final/field non-conformance; disposition decisions;
5-Why/Ishikawa/fault-tree/8D investigations; CAPA creation or review; SPC
signal interpretation; audit-finding response; supplier corrective action.

## Operating sequence
1. **Detect** via inspection, SPC alert, test failure, complaint, audit.
2. **Contain before analysing**: quarantine/tag suspect stock, production
   hold, stop-ship; bound the population by lot, date, serial, supplier
   shipment, tool, shift — including WIP, finished goods, in-transit, and
   at-customer stock when risk warrants.
3. **Classify severity** (critical/major/minor) by safety, regulatory, and
   customer impact; severity drives who must be told and how fast.
4. **Investigate** with a method matched to problem shape (table below).
5. **Dispose** through the authorised board, not an individual signature.
6. **Correct and prove it**: implement, verify implementation, then validate
   effectiveness over a defined window before closing.

## NCR lifecycle essentials
- **Identification**: finder, location (incoming/in-process/final/field),
  requirement violated (spec clause, drawing rev), quantity, lot/batch
  traceability. Anyone may raise one; nobody may quietly sort-and-forget.
- **Documentation**: QMS NCR number; part + revision, PO/work order, actual
  measurements vs tolerance, photos, inspector, equipment/calibration ID.
  Observation separate from opinion.
- **Scope investigation**: isolated piece or systemic lot? Check sibling
  lots from the same shipment/run, upstream and downstream stock, and
  whether the same escape could have passed other product.
- **Disposition (MRB — quality + engineering + manufacturing; customer
  participates where the standard/customer requires, e.g. aerospace)**:
  - *Use-as-is*: functionally acceptable despite drawing miss; needs
    engineering justification/concession, customer approval where required
    (AS9100 §8.7.1; automotive customer notification/concession rules).
  - *Rework*: restored to full conformance by an approved, documented
    instruction, then re-inspected to the original spec; track rework cost.
  - *Repair*: made functional but permanently deviating from spec; needs
    engineering disposition and often customer concession. Not rework.
  - *Return to vendor*: SCAR/CAR issued, debit memo or replacement PO,
    response tracked, scorecard updated.
  - *Scrap*: quantity, cost, traceability, authorised approval (management
    sign-off above a value threshold); witnessed destruction for serialised
    or safety-critical parts so they cannot re-enter the stream.

### Disposition decision order (first applicable rule governs)
1. Safety/regulatory characteristic affected → never use-as-is; rework to
   full conformance or scrap.
2. Meets design spec but not a tighter customer spec → customer concession
   before any disposition.
3. No form/fit/function impact and within MRB authority → use-as-is with
   written engineering rationale.
4. Reworkable to full conformance → rework, unless rework cost exceeds
   roughly 60% of replacement cost, when scrap is usually cheaper once
   re-inspection and delay are priced.
5. Supplier-caused → RTV + SCAR; if production cannot wait, use-as-is/rework
   only with documented cost recovery from the supplier.

## Root cause: pick by shape, budget honestly
| Situation | Method | Typical effort |
|---|---|---|
| Simple, single causal chain | 5 Whys, each step evidence-checked | 1–2 h |
| Several plausible cause families | Ishikawa 6M (Man, Machine, Material, Method, Measurement, Mother Nature/environment) then 5 Whys on likely branches | 4–8 h |
| Recurring, process-wide, or customer-mandated | 8D team process D0–D8 | 20–40 h |
| Safety-critical / high severity | Fault tree (AND/OR gates), quantitative if failure-rate data exists | 40–80 h |

8D skeleton: D0 recognise + emergency response, D1 team, D2 define problem
(IS / IS-NOT), D3 interim containment, D4 root cause (occurrence + escape),
D5 choose corrective actions, D6 implement + validate, D7 prevent recurrence
(systemic — similar lines/products), D8 close and recognise the team.

Red flags you stopped at a symptom: the "cause" contains *error* (human error
is never a root cause — why did the system allow and not detect it?); the
action is "retrain the operator" alone; no escape-point analysis; cause
chosen before data. Always separate **occurrence** cause, **escape/detection**
cause, and **systemic** cause.

## CAPA discipline
- Not every NCR earns a CAPA. Triggers: same failure mode 3+ times, customer
  complaint, audit finding, field failure, adverse SPC trend, regulatory
  observation. Over-opening CAPAs dilutes the system as surely as under-opening.
- Correction fixes this instance; corrective action prevents recurrence of an
  existing problem; preventive action addresses a potential problem not yet
  seen (risk analysis, trend, similar-process review).
- Actions must be specific and measurable: not "improve inspection" but
  "add calibrated torque verification at Station 12, 100% check, effective
  [date], owner [name]".
- **Verification** = implemented as planned (fixture installed, instruction
  revised). **Validation/effectiveness** = recurrence actually stopped.
  Close only on both.
- Minimum effectiveness window: ~90 days for process changes, 3 production
  lots for material changes, or one full audit cycle — whichever yields
  meaningful evidence. Zero recurrences of the failure mode in-window; a
  recurrence reopens the same CAPA, it does not spawn a fresh one.
- Regulatory anchors: FDA 21 CFR 820.90 (nonconforming product), 820.100
  (CAPA), 820.198 (complaints), 820.250 (statistical techniques) — CAPA is
  the subsystem FDA cites most; IATF 16949 §10.2.3–10.2.6; AS9100 §10.2;
  ISO 13485 §8.5.2–8.5.3 with ISO 14971 risk management.
- Also review leading indicators at closure (process PPM, complaint rate for
  the family), not only the single failure mode.

## SPC and inspection in brief
Control limits derive from process data; specification limits from
design/customer. Chart choice: X-bar/R subgroups n=2–10, X-bar/S n>10, I-MR
for n=1 (batch/destructive), p/np for defective counts, c/u for defects.
Cp = potential (spread vs spec width); Cpk = actual (centring-adjusted);
Pp/Ppk use overall long-term variation vs within-subgroup for Cp/Cpk.
Capability claims require stability, suitable distribution, and an adequate
gauge (R&R) first. Western Electric signals include 1 point beyond 3σ,
9 consecutive points one side of centre line, 6 steadily rising/falling —
react per the reaction plan to special causes; adjusting a stable process on
common-cause noise (tampering) increases variation. AQL sampling
(ANSI/ASQ Z1.4 / ISO 2859-1): level I/II/III (II standard), lot size, AQL,
code letter; tighten/reduce/skip-lot by switching rules in the reference.

## Supplier quality in brief
Audits: process (observe work), system (QMS documents/records), product
(characteristics). Scorecards: PPM, on-time delivery, SCAR response time,
SCAR effectiveness/recurrence, lot acceptance — weighted by business impact
and shared with the supplier. SCARs expect 8D-grade analysis, typically
10 business days to respond. ASL entry needs qualification (first article,
capability study, system audit); removal is a major business decision.
Develop-vs-switch: invest when capability is unique or switching cost is
high; switch when response quality stays superficial. Escalation ladder and
inspection switching table: reference file.

## Cost of quality (Juran)
Prevention (training, validation, design review, supplier qualification,
SPC, poka-yoke) typically 5–10% of COQ and returns many times its cost in
avoided failure; appraisal (inspection, test, calibration, audit) 20–25%;
internal failure (scrap, rework, MRB, delay) 25–40%; external failure
(returns, warranty, field service, recall, liability, reputation) 25–40%
and the most volatile per incident. Use the split to price inspection cuts
and prevention investment honestly; total COQ target <3% of revenue,
red flag >5%.

## Communication tone
Routine internal NCR: direct, factual, numbers first. Management: impact
first (production, customer risk, money), then detail. Supplier SCAR:
specific, documented, never accusatory — data speaks. Customer (shipped
product): what you know, containment done, what they must do, timeline,
named contact; transparency beats delay. Regulator: factual, accountable,
structured to the expected format (e.g. FDA 483 response). Templates in
reference.

## Escalation triggers (act, don't deliberate)
Safety-critical NC → VP Quality + Regulatory within 1 h. Field failure/
complaint → dedicated investigator + account team within 4 h. Repeat mode
3+ → mandatory CAPA + management review within 24 h. Falsified supplier
documents → quarantine everything from that supplier, notify regulatory/
legal immediately. NC on shipped product → customer notification protocol
within 4 h. External audit finding → management review + response plan
within 48 h. CAPA >30 days overdue → Quality Director within a week.
NCR backlog >50 open → process/resource review within a week.
Chain: Quality Engineer → Supervisor (4 h) → Manager (24 h) → Director
(48 h) → VP Quality (72 h+, or immediately if safety-critical).

## Verification gate
- [ ] Containment + suspect scope documented before analysis
- [ ] Disposition authorised at the right level; traceability intact
- [ ] Occurrence, escape, and systemic causes each evidence-backed
- [ ] CAPA effectiveness criterion set up front and met before closure
- [ ] Supplier/customer/regulator notifications made inside their clocks

Additional worked material: [references/extra-depth.md](references/extra-depth.md).
