---
name: healthcare-phi-compliance
description: Protect PHI/PII in healthcare software — data classification, row-level access control, tamper-evident audit trails, and plugging leak vectors in logs, URLs, errors, and browser storage. Use whenever code touches patient or clinician data. Engineering guidance, not legal advice.
---

# PHI/PII Compliance Patterns

Patient data leaks through boring places: a log line, a URL parameter, an
error message, a support screenshot. This skill is about engineering those
paths shut. It supports — never replaces — your organization's compliance
program and legal counsel.

## Classify before you code

Tag every field by sensitivity at design time: direct identifiers (name,
MRN, phone, address, dates), clinical data (diagnoses, notes, results),
and operational data (timestamps, device IDs). Schema comments or column
metadata should carry the classification so future developers and scanners
can see it. If a field's classification is unclear, treat it as PHI until
compliance says otherwise. Collect and retain the minimum the workflow
needs; data you never stored cannot leak.

## Access control at the data layer

- Authenticate every request; authorize per record, not per screen.
  Hiding a button is not access control — the API must deny.
- Enforce tenant/facility isolation in the database where possible
  (row-level security policies keyed to the caller's facility/role), so a
  buggy query still cannot cross boundaries. Application checks are the
  second layer, not the only one.
- Minimum necessary: role permissions grant the smallest data slice the
  job requires. Break-glass emergency access, if supported, is explicit,
  time-boxed, reason-required, and heavily audited.
- Service-role/admin keys never ship to clients. Client code holds only
  credentials scoped to the signed-in user.
- Sessions time out; sensitive actions re-authenticate per policy.

## Audit trail

Record reads of patient records (not just writes), exports, prints, and
permission changes: actor, patient reference (opaque ID), action,
timestamp, source. Audit storage is append-only and tamper-evident
(hash-chained or write-once), access to it is itself restricted and
audited, and retention follows policy. If you cannot answer "who saw this
record last Tuesday", the audit trail is not finished.

## Leak vectors — check each one

| Vector | Rule |
|---|---|
| Logs | Log opaque IDs and event types, never names, MRNs, notes, or request bodies containing PHI. Scrub structured loggers by allowlist, not denylist. |
| URLs | No identifiers or clinical terms in paths/query strings; they persist in history, proxies, and analytics. |
| Errors | Client-facing errors are generic with a correlation ID; detail goes to access-controlled server logs without PHI. |
| Browser storage | No PHI in localStorage/sessionStorage/IndexedDB; keep it in memory, refetch on demand. |
| Analytics/crash reports | Treat as third-party disclosure: no PHI events, scrub breadcrumbs and payloads, verify vendor agreements before enabling. |
| Exports/downloads | Authenticated, authorized, audited, expiring links; watermark or log bulk exports per policy. |
| Screenshots/support | Synthetic data in docs and tickets; train support to request redacted examples. |
| LLM/AI features | PHI goes only to providers under appropriate agreements, with minimization/redaction; prompts and outputs are disclosures. |
| Backups/dev copies | Encrypted, access-controlled, retention-bound; production PHI never lands in dev/test — use synthetic data. |

Encryption in transit (TLS) and at rest is table stakes; key management
and rotation belong to your platform standards.

## Safe vs unsafe, concretely

```text
Unsafe: log.info("loaded patient", { name, mrn, diagnosis })
Safe:   log.info("patient_record_viewed", { actorId, patientRef, requestId })

Unsafe: GET /patients/123-45-6789/results?diagnosis=...
Safe:   GET /patients/{opaqueId}/results   (authorization checked server-side)

Unsafe: throw new Error(`No record for ${patientName}`)
Safe:   throw new NotFoundError(correlationId)  // detail stays server-side
```

## Review workflow for a change touching patient data

1. Identify every PHI field the change reads, writes, logs, or transmits;
   confirm classification tags.
2. Trace each field to its sinks (DB, logs, analytics, third parties,
   client storage) and check the table above.
3. Verify authorization tests: wrong role, wrong facility, guessed ID.
4. Confirm audit entries for new read/write/export paths.
5. Run the PHI checks in `healthcare-eval-harness` before release.

## Verification gate

- [ ] New PHI fields classified in schema; minimum-necessary justified
- [ ] Row-level isolation enforced in DB and tested cross-facility
- [ ] No PHI in logs, URLs, errors, analytics, or browser storage (tested)
- [ ] Reads/writes/exports audit-logged with opaque references
- [ ] No privileged keys in client code; sessions time out
- [ ] Third parties touching PHI have agreements on file (compliance-owned)

## Pitfalls

- Denylist log scrubbing that misses the next field someone adds.
- "Temporary" debug logging of full patient objects that ships.
- Copying production data to staging for a realistic test.
- Assuming a vendor is compliant because their marketing page says so —
  agreements and data-flow review decide.
- Forgetting clinician PII (personal emails, schedules) is also protected data.
