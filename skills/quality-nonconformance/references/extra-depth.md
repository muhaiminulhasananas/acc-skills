# Extra depth: sampling maths, audits, worked dispositions

## AQL worked example
Lot of 10,000, General Inspection Level II → code letter L (from the Z1.4
lot-size table), sample size 200. At AQL 1.0 for major defects the accept/
reject numbers for code L are Ac 5 / Re 6 (verify against your controlled
copy of the standard before use — tables are normative). Finding 18 of 50
pieces out of spec in a preliminary check, as in a typical dimensional
escape, is not a borderline sampling outcome: it indicates a shifted
process, and the correct response is containment + SCAR + tightened
inspection, not re-sampling until a pass appears. Re-sampling to overturn
a rejection without a documented sampling error is an audit finding and,
in regulated industries, a data-integrity issue.
Accept-zero (c=0) plans suit critical characteristics: any defect rejects
the lot, sample sizes are smaller for the same consumer protection at low
AQL, and the producer-risk conversation must happen with the supplier up
front. Choose defect classes deliberately: critical (safety/regulatory,
AQL 0/c=0), major (function, AQL ~0.65–1.0), minor (cosmetic, AQL ~2.5–4)
are common starting points, adjusted by customer requirements.

## Measurement system before process conclusions
Gauge R&R: %GRR <10% of tolerance acceptable, 10–30% conditional (cost/
criticality decision), >30% unacceptable for disposition decisions.
Number of distinct categories (ndc) ≥5 for process control use. Bias,
linearity, and stability studies complete the MSA picture in automotive
(IATF) contexts. A capability study on an unqualified gauge measures the
gauge. Calibration status of every instrument cited in an NCR is part of
the evidence; expired calibration invalidates the measurements taken with
it and widens the suspect population to everything measured since expiry.

## Audit readiness and finding response
Traceability drill: pick a shipped serial/lot and reconstruct materials,
process parameters, inspection records, operator, equipment, and
disposition history within hours, not days. Document control: obsolete
work instructions physically absent from stations. Training records match
who actually ran the process. Finding response structure: acknowledge the
observation, immediate correction + containment, root cause (systemic —
why did the QMS allow it), corrective action with dates/owners,
effectiveness check, and extent-of-condition review across similar
processes/products. Responses that only fix the cited instance invite
repeat findings, which escalate severity at the next audit.

## Worked disposition economics
Rework vs scrap: part value $40, rework labour 25 min at $60/h = $25,
re-inspection $6, delay/expedite cost $8 → $39 vs $40 replacement, before
risk of rework-induced defects. The 60%-of-replacement rule of thumb
exists because fully-loaded rework cost is systematically underestimated:
supervision, MRB time, retest, schedule disruption, and warranty risk on
reworked units. Price all of it or scrap honestly.
Use-as-is justification quality bar: analysis or test evidence that form/
fit/function/reliability/safety are unaffected across the tolerance stack
and service life — "it assembled fine" is not justification for a
dimension that controls fatigue, sealing, or interchangeability.

## CAPA ageing and trend review
Monthly: open CAPAs by age/owner, overdue actions, recurrence by failure
mode and process, effectiveness checks due. Pareto of NCR causes usually
shows a few systemic drivers (documentation, training system, measurement,
supplier control) behind many instance-level NCRs — preventive action
belongs there. Escalate CAPAs >30 days overdue to the Quality Director
with resource asks, not status theatre. Close the loop in management
review: COQ trend, PPM, complaint rate, audit findings, CAPA
effectiveness rate — the QMS improving or decaying is visible there first.
