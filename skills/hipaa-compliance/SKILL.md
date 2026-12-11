---
name: hipaa-compliance
description: HIPAA decision framework for US healthcare software — whether data is PHI, covered-entity/business-associate roles, BAA gates for vendors and AI providers, minimum-necessary access, and auditability. Use when a task explicitly involves HIPAA. Engineering guidance, not legal advice.
---

# HIPAA Compliance Decisions

This skill is the HIPAA-specific overlay on general PHI engineering
(`healthcare-phi-compliance` holds the implementation patterns). Use it to
make and record decisions; it does not replace compliance counsel, and
nothing here certifies a product as "HIPAA compliant" — compliance is an
organizational program of safeguards, policies, training, and agreements,
of which code is one part.

## The five questions, in order

1. **Is this PHI?** Health information that identifies (or could identify)
   an individual, held by a covered entity or business associate. When
   unsure, treat it as PHI until compliance rules otherwise. De-identified
   data has specific regulatory methods — do not improvise anonymization.
2. **Who are we in this flow?** Covered entity, business associate, or
   neither determines obligations and which agreements must exist before
   data moves.
3. **Does every vendor in the path have a BAA?** SaaS tools, analytics,
   crash reporting, support platforms, observability, and LLM/AI providers
   are blocked by default for PHI until a Business Associate Agreement
   and the actual data flow are confirmed. "They say they're HIPAA-ready"
   is not a BAA.
4. **Is access minimum-necessary?** Each role sees the smallest PHI slice
   its job requires, enforced at the API/data layer, with break-glass
   paths explicit and audited.
5. **Can we audit it?** Reads, writes, exports, and disclosures of PHI are
   logged with actor, record reference, and time, in tamper-evident
   storage, retained per policy.

A "no" or "unknown" on questions 3–5 blocks the design until resolved;
proceeding anyway is a compliance decision for accountable humans, not an
engineering shortcut.

## Hard guardrails

- No PHI in logs, analytics events, crash reports, AI prompts, URLs,
  browser storage, screenshots, tickets, or example payloads.
- Prefer opaque internal IDs everywhere outside the clinical UI itself;
  names, MRNs, and contact details stay out of systems that do not need them.
- Authenticated, scoped authorization on every PHI endpoint; tenant and
  facility isolation enforced in the data layer.
- Encryption in transit and at rest; unique user IDs, automatic logoff,
  and audit controls are baseline safeguards, not enhancements.
- Suspected improper disclosure is escalated immediately through the
  organization's incident process — breach assessment has regulatory
  clocks; engineering's job is fast, accurate facts, not quiet fixes.

## Worked examples

**"Add AI visit summaries to our clinician dashboard."**
The summarization provider will receive PHI → BAA required before any
real data flows; minimize what is sent (relevant note sections, not the
whole chart); summaries influencing care also trigger clinical-safety
review (`healthcare-cdss-patterns`); log generation and clinician edits
for audit. Prototype with synthetic notes only.

**"Send support transcripts to our analytics stack."**
Assume transcripts contain PHI. Without a BAA-covered analytics path,
block the design; offer a redacted, non-PHI event model (categories,
counts, resolution times) that answers the product question without the
disclosure.

**"Export patient lists for a partner integration."**
Confirm the partner's role and agreement, scope fields to minimum
necessary, use authenticated expiring transfer (never email attachments),
audit the export, and agree retention/deletion terms before building.

## Decision record

For each HIPAA-relevant feature, leave a short record: data involved and
classification, roles, vendors and BAA status, access model, audit
coverage, open questions for compliance. Future reviewers should not have
to reverse-engineer why a data flow was considered acceptable.

## Verification gate

- [ ] PHI determination and organizational role recorded
- [ ] Every vendor touching PHI has a confirmed BAA or the flow is blocked
- [ ] Minimum-necessary access enforced and tested at the API layer
- [ ] Audit logging covers reads, writes, exports, disclosures
- [ ] No PHI in logs/prompts/analytics/URLs/storage (see PHI skill checks)
- [ ] Open compliance questions escalated, not assumed away

## Pitfalls

- Treating HIPAA as a feature checklist a developer can "complete".
- Piloting with real patient data on a vendor "while the BAA is in progress".
- Forgetting subcontractors: your vendor's subprocessors are in the chain too.
- Assuming patient consent in the UI substitutes for required agreements
  or authorizations — consent flows have their own regulatory shape.
- Quietly fixing a suspected disclosure without triggering incident process.
