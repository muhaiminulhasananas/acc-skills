# NCR, CAPA, SPC, and supplier detail

## Regulatory map — what each regime adds
- **FDA 21 CFR 820 (QSR, medical devices)**: 820.90 nonconforming product,
  820.100 CAPA, 820.198 complaint handling, 820.250 statistical techniques.
  Auditors trace complaint → NCR → CAPA → effectiveness evidence; a break in
  that chain is a finding even if product was fine.
- **IATF 16949 (automotive)**: ISO 9001 plus customer-specific requirements,
  control plans, PPAP, MSA, 8D reporting, special-characteristic control.
  Customer concession/notification rules override internal convenience.
- **AS9100 (aerospace)**: product safety, counterfeit-part prevention,
  configuration management, first-article inspection (AS9102), key
  characteristics; customer approval for use-as-is/repair dispositions.
- **ISO 13485 (medical, EU-aligned)**: risk management (ISO 14971),
  traceability, design controls; clinical/post-market data feeds CAPA.
- **Control plans** (required in automotive, good practice everywhere):
  characteristic, method, frequency, sample size, reaction plan, owner, per
  process step — a living document revised when the process or a CAPA changes
  it, not a launch artefact filed away.

## Worked example A — incoming lot failure
10,000 moulded housings fail AQL Level II sampling; a critical-to-function
bore is +0.15 mm over tolerance. Sequence: (1) quarantine the lot and check
whether earlier lots from the same tool/cavity are in WIP or finished goods;
(2) 100% sort only if the measurement is fast and reliable, otherwise RTV —
sorting a critical dimension with a marginal gauge manufactures escapes;
(3) SCAR with measurement data (actuals, sample size, gauge ID), containment
expectation at the supplier (their stock, in-transit, other customers if
safety-relevant), 10-business-day 8D response; (4) tighten inspection on the
next lots per switching rules; (5) scorecard PPM and lot-acceptance updated;
(6) if production must run, concession/rework only with engineering
justification and cost recovery documented — not a verbal "use them".

## Worked example B — SPC signal inside specification
X-bar chart, filling line: 9 consecutive points above the centre line
(Western Electric rule 2), all inside spec. The process has shifted
(special cause) even though product still conforms. Correct response:
follow the reaction plan — investigate assignable causes (new material lot,
temperature drift, filler wear, recalibration), increase sampling if the
plan says so, and assess product since the shift began. Wrong responses:
ignoring it because "still in spec" (the shift will reach the limit), or
recentring the filler by the observed offset without finding the cause
(tampering if the signal was noise; masking if it was real). Document the
signal, action, and outcome on the chart record.

## Worked example C — field failures, escape analysis
OEM reports 3 failures in 500 units, same mode. 8D: D3 containment at the
customer (sort/return suspect date codes); D4 occurrence cause (e.g. solder
voiding from a profile change) **and** escape cause (final test does not
exercise the failing condition — the test passed defective units); fault
tree if interacting causes are plausible. Corrective actions must close
both holes: fix the profile *and* add/strengthen the detection step, then
validate over 90 days / agreed volume with field-return monitoring as a
leading indicator. Closing on the process fix alone leaves the escape open
for the next mode.

## RCA depth notes
- **5 Whys failure mode**: branching reality forced into one chain; each
  "why" answered by opinion. Verify with data (measurements, logs, trials)
  and stop at a cause the organisation can act on and control.
- **Ishikawa** is a brainstorming frame, not evidence: generate candidate
  causes across 6M, then test the likely branches. Measurement causes are
  chronically under-weighted — check gauge R&R and calibration before
  blaming the process.
- **Fault tree**: top event decomposed through AND/OR gates; quantitative
  when failure rates exist; expected for aerospace safety and medical
  post-market analysis. AND gates show where redundancy protects you;
  single-point OR branches are your fragility list.
- **Multiple interacting causes** (tool wear × material variation × gauge
  limit): 5 Whys will pick one and miss the interaction — use Ishikawa/FTA
  plus designed checks (swap one factor at a time on retained samples).

## SPC reference detail
| Data | Chart | Notes |
|---|---|---|
| Continuous, subgroup 2–10 | X-bar / R | Rational subgroups: within = short-term noise |
| Continuous, subgroup >10 | X-bar / S | S uses all data, better for large n |
| Continuous, n=1 | I-MR | Batch, destructive, slow processes |
| Fraction defective | p (varying n) / np (fixed n) | Attribute, pass/fail per unit |
| Defects per unit | c (fixed area) / u (varying) | Multiple defects per unit possible |

Capability: Cp=(USL−LSL)/6σwithin; Cpk=min[(USL−μ),(μ−LSL)]/3σwithin;
Pp/Ppk substitute overall σ. Rules of thumb: Cpk ≥1.33 capable for most
characteristics, ≥1.67 for critical/safety or new processes (customer
requirements govern). A high Cp with low Cpk = well-spread but off-centre —
recentring is cheap; low Cp = variation itself must shrink (equipment,
material, environment). Never quote capability from an unstable process or
an unqualified gauge; check normality/transform for skewed data (e.g.
flatness, runout bounded at zero).

Common vs special cause: common-cause variation is the process as designed —
reducing it needs fundamental change. Special cause is assignable — find and
remove it. Reacting to common cause as if special (adjusting after every
point) inflates variation; treating special cause as common lets shifts run
into scrap or escapes.

## Incoming inspection: AQL, LTPD, skip-lot, CoC
- **AQL plans (Z1.4 / ISO 2859-1)**: inputs are inspection level (I reduced
  sample, II standard, III larger sample), lot size → code letter, AQL by
  defect class (critical typically AQL 0 / accept-zero plans; major/minor
  per agreement). Output: sample size and accept/reject numbers.
- **AQL vs LTPD**: AQL protects the producer (good lots rarely rejected);
  LTPD (lot tolerance percent defective) protects the consumer (bad lots
  usually rejected). Know both risks before promising a customer a plan
  "guarantees" quality — sampling bounds risk, it does not eliminate it.
- **Switching rules**: normal → tightened after 2 of 5 consecutive lots
  rejected; tightened → normal after 5 consecutive accepted; reduced after
  sustained acceptance (commonly 10+ lots) with production steady; any
  rejection under reduced → back to normal; prolonged tightened rejection
  (e.g. 10 lots) → suspend and escalate to procurement. Customer complaint
  traced to incoming material → tightened immediately regardless of level.
  New supplier, first ~5 lots → tightened or 100%.
- **Skip-lot**: after qualification (typically 10+ consecutive accepted lots
  at normal), inspect every 2nd/3rd/5th lot; revert on any failure.
- **CoC reliance**: new supplier = always inspect; qualified with history =
  CoC plus reduced verification; critical/safety characteristics = verify
  regardless of paper. A CoC is evidence only if the supplier's measurement
  system is trustworthy — audit it.

## Supplier escalation ladder
| Stage | Trigger | Action | Clock |
|---|---|---|---|
| 1 SCAR | One significant NC, or 3+ minor in 90 days | Formal SCAR, 8D response | 10 d response, 30 d implement |
| 2 On watch | Late/ineffective SCAR response | Increased inspection, probation, procurement notified | 60 d to improve |
| 3 Controlled shipping | Continued failures on watch | Supplier inspection data with each shipment, or third-party sort at supplier cost | 90 d sustained improvement |
| 4 New source | No improvement under controlled shipping | Qualify alternate, reduce allocation | 3–12 months by industry |
| 5 ASL removal | Failure/unwillingness to invest | Remove from approved list, transition all parts | Complete before final PO |

Scorecard metrics: PPM, on-time delivery, SCAR response time, recurrence
rate, lot acceptance. Weight by business impact (a PPM miss on a safety part
outweighs delivery), share results, and tie new-business awards to them.

## Templates (adapt to your QMS)
- **Internal NCR notice** — Subject: `NCR-{no}: {part} — {defect}`. Body:
  found what/where, spec clause, quantity + lots, containment status, scope
  assessment, owner, next update time.
- **SCAR** — Subject: `SCAR-{no}: NC on PO {po} — response by {date}`.
  Include part/lot, spec, measurement data, quantity, impact, required
  response format (8D), containment expectation, cost-recovery notice.
- **Customer notification** — Lead with containment, traceability
  (lot/serial list), requested customer action, corrective timeline, direct
  quality contact. Send before they find it themselves whenever shipped
  product is suspect.
- **Routine vs significant wording**: routine = facts and numbers;
  significant = impact first, then facts, then decision needed.

## Performance indicators (weekly review, monthly trend)
| Metric | Target | Red flag |
|---|---|---|
| NCR closure, median | <15 business days | >30 |
| CAPA on-time closure | >90% | <75% |
| CAPA effectiveness (no recurrence) | >85% | <70% |
| Supplier PPM (incoming) | <500 | >2,000 |
| Cost of quality / revenue | <3% | >5% |
| Internal defect rate | <1,000 PPM | >5,000 |
| Customer complaints per 1M units | <50 | >200 |
| Aged NCRs >30 days | <10% of open | >25% |

Pair this skill with your NCR template, disposition-authority matrix, SPC
rule set, and CAPA evidence requirements so every investigator uses identical
definitions.
