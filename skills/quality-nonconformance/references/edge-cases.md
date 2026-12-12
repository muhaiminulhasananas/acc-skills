# Edge cases and judgement calls

1. **Field failure your inspection passed.** Resist questioning the
   customer's data first. Reproduce with retained samples, check whether
   your test exercises the field condition, and treat the escape point as a
   primary suspect. Containment may need to extend to customer stock.
2. **Falsified supplier CoCs.** Quarantine all material from that supplier —
   WIP and finished goods included — notify regulatory/legal immediately,
   assess shipped product, and suspend the supplier pending investigation.
   Every prior acceptance based on their paper is now suspect.
3. **In control, but complaints rising.** Your process is stable and capable
   against your spec, yet the customer's process is sensitive to variation
   inside that spec. The fix is capability/centring improvement or a
   tightened agreed spec — not arguing that you meet the drawing.
4. **NC found on shipped product.** Containment extends downstream: customer
   incoming, their WIP, possibly their customers. Notification speed scales
   with safety risk; safety-critical means immediate, with traceability list
   attached.
5. **Recurrence after CAPA closure.** Audit the original RCA before writing
   new actions: "operator error + retraining" almost guarantees this outcome.
   Reopen the original CAPA and redo D4 properly.
6. **Intermittent, non-reproducible defect.** Cannot reproduce ≠ does not
   exist. Increase sample size/monitoring, correlate with shift, ambient
   temperature/humidity, material lot, tool age; retain suspect units for
   teardown rather than scrapping the evidence.
7. **NC discovered during a regulatory audit.** Acknowledge, document, and
   process it as a normal NCR with formal investigation. Minimising in front
   of an auditor converts a finding into a credibility problem.
8. **Sorting as containment.** 100% sort is only as good as the detection
   method: validate gauge/method on known-good and known-bad samples first,
   record sort yield, and time-box sorting — it is containment, not a
   corrective action, and its cost belongs in the COQ/internal-failure line.

## Decision tables added for practice
**CAPA or NCR-only?** Open CAPA if any of: repeat mode (≥3), safety/
regulatory impact, customer complaint or audit finding, field failure,
adverse trend, systemic cause suspected. Otherwise disposition + trend the
NCR; review trends monthly so "minor" repeats surface before they qualify
the hard way.

**Sort, rework, or scrap (suspect lot)?** Sort when detection is reliable
and fast relative to lot value; rework when an approved instruction restores
full conformance at <~60% of replacement cost including re-inspection;
scrap when safety/regulatory characteristics are involved, detection is
unreliable, or economics fail. Document the arithmetic — auditors and
finance both ask.

**Stop the line?** Stop for safety/regulatory risk, uncontrolled process
(SPC special cause with product impact), or unknown suspect scope. Running
to "build ahead then sort" converts a bounded problem into an unbounded one.

## Verification checklist (extended)
- [ ] Suspect population bounded by traceability, including shipped stock
- [ ] Measurement system qualified for the decisions being made on it
- [ ] Disposition authority matches severity; concessions documented
- [ ] RCA tested against data, not consensus; escape cause addressed
- [ ] CAPA actions specific, owned, dated; effectiveness window defined
- [ ] Inspection level / supplier status adjusted per switching rules
- [ ] Metrics updated: PPM, COQ, CAPA ageing, recurrence tracking
