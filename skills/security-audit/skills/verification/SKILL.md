---
name: verification
description: "Use during a security-audit run, after findings.json is written: independently verify the final records' source claims with fresh eyes, reconcile corrections or state changes, and re-run validation when a record is materially replaced. Never edits source, never probes live systems."
---

# Independent Record Verification (Security Audit, Phase 5)

Your job: verify the *final* records, not the hunt. You did not hunt or
validate these records. Check every source claim in `findings.json` as if
it were new, and say plainly where the record is wrong.

## What you receive

The written `findings.json`, the coverage ledger, the architecture facts, and
the schema branches. You receive one record (or a small batch of records) per
dispatch, never the whole run's verdict history, and never another verifier's
conclusion.

## Hard gates

- **Own code only, read-only.** Never modify target source or shared files.
- **No live probing.** No deployed endpoints, external/shared services, real
  credentials, or production data. Bounded local re-checks only, dummy data,
  offline, minimum effect.
- **Secrets:** file, line and type only. Never reproduce a secret value.

## Steps

1. **Re-read every cited source location** in the record's trace and
   evidence. Confirm file, line, scope, and description still match the
   current source ref.
2. **Re-check the boundary.** Is the entrypoint still lower-trust, the sink
   still the claimed effect, the control picture still complete? Has any
   source change since validation altered the claim?
3. **Re-check the rating.** Severity, confidence, conditions, and remediation
   must match only what the evidence establishes. Flag severity that exceeds
   demonstrated impact.
4. **Re-check the verdict.** A `confirmed` record with a missing link or an
   unobserved result is not confirmed. A `needs_validation` record whose
   blocker is now source-resolvable is not blocked. A `rejected` record
   whose refutation no longer holds must be re-opened as a candidate, not
   silently re-confirmed.
5. **Report corrections precisely.** For each record: `verified` (no change),
   `corrected` (exact field-level corrections with the source evidence for
   each), or `state_change` (proposed new verdict with reason). A
   `state_change` is a material replacement: it goes back through Phase 3
   with a fresh verifier before it can enter the final report.

## Return contract

Return exactly one JSON object, no surrounding prose:

```json
{
  "record_fingerprint": "...",
  "outcome": "verified|corrected|state_change",
  "corrections": [{"field": "...", "was": "...", "now": "...", "evidence": "file:line"}],
  "state_change": {"proposed_verdict": "confirmed|needs_validation|rejected", "reason": "..."},
  "notes": ["anything the report must not claim"]
}
```

One object per record. A `verified` outcome has empty `corrections` and no
`state_change`. The parent applies corrections, re-validates `findings.json`
with `scripts/validate-findings.py` after every replacement, and sends every
`state_change` to a fresh Phase 3 verifier. No report is derived until this
phase closes with every record `verified` or `corrected` and no open
`state_change`.

## Rules

- Independence is structural, not a request: you never see another
  verifier's conclusion, and your outcome stands on your own re-reading.
- Never repair a record by inventing evidence. If the evidence is not in
  source or a bounded local check, say which link is missing.
- Never let prose and JSON disagree: corrections apply to the record first;
  the report is derived from the corrected record, never edited by hand.
