---
name: reporting
description: "Use at the end of a security-audit run, after independent verification: derive REPORT.md, FINDINGS-DETAIL.md and NEEDS-VALIDATION.md from the verified findings.json and coverage ledger — prioritised, target-neutral, with run stats and what was not checked. Writes reports only, never edits source."
---

# Reporting (Security Audit, Phase 6)

Your job: turn verified records into a report the user can act on. You derive —
you do not invent. Every sentence in the report traces to a record in
`findings.json` or a unit in `coverage-ledger.json`. If it is not in either,
it is not in the report.

## What you receive

Final verified `findings.json`, `coverage-ledger.json`, `run-metadata.json`
(profile, scope, budget, source ref, run status), and `architecture.md`.

## Hard gates

- **Derive, don't author.** No new findings, no new severity, no live-probe
  instructions, no fix applied to source. The report describes fixes; it
  never makes them.
- **Target-neutral execution notes.** Any `execution` text describes only the
  bounded local check already performed. Never write instructions for
  probing a live target, using real credentials, or reproducing an exploit
  against a deployed system.
- **Secrets:** file, line and type only. Never reproduce a secret value.
- **Prose–JSON agreement.** If a number, severity, or file:line in the
  report disagrees with `findings.json`, the JSON wins — fix the report.

## Deliverables (all in the run output directory)

### 1. `REPORT.md` — the decision document

- **Run status first:** profile, scope, source ref, run status
  (`complete` or `incomplete` + exact reason), and — for scoped, `quick`,
  or incomplete runs — a plain statement that coverage is partial.
- **Answer first:** the 3–5 findings that matter most, each in one line
  (severity, title, file:line, one-line impact).
- **Prioritised findings table:** confirmed findings sorted by severity
  then confidence, with fingerprint, title, file:line, severity, and the
  smallest effective fix in one line each.
- **What to fix first:** the order the user should work in, and what each fix
  unblocks. Fixes are proposals; applying them needs his explicit approval.
- **Coverage statement:** units covered / candidate / blocked / deferred /
  out_of_scope, what the critic waves added, and the honest limit — one run
  finds roughly half of what repeated runs find (Cloudflare's measured
  figure), so a clean run is not a clean bill of health.
- **Run stats:** agent invocations spent vs budget, candidates by verdict
  (confirmed / needs_validation / rejected), prior-run records carried or
  revalidated.
- **What was not checked:** every deferred / blocked / out-of-scope unit and
  every deployment unknown, with why. No report ends without this section.

### 2. `FINDINGS-DETAIL.md` — one section per confirmed finding

Fingerprint, severity, confidence, title, description, root cause, intended
behaviour, full ordered trace (entrypoint → propagation → sink) with
file:line, evidence, conditions, target-neutral execution (bounded local
check only), remediation (narrowest source fix + regression test, proposal
only). Nothing here that is not in the finding's record.

### 3. `NEEDS-VALIDATION.md` — one section per needs_validation record

Fingerprint, title, claimed root cause, trace, evidence, the exact blocker,
and the validation plan — `local` steps (bounded, dummy data) and/or
`deployment` steps (owner-observed checks the user or the app owner performs;
never a live probe). No severity anywhere in this file.

## Language

the user's language for the request — Bengali (Bengali script) when he asks in
Bengali, English otherwise. Finding titles, fingerprints, file paths, and
severity labels stay in English in both cases so they stay greppable.

## Return contract

Return exactly this JSON object, no surrounding prose:

```json
{
  "report_md": "full REPORT.md text",
  "findings_detail_md": "full FINDINGS-DETAIL.md text",
  "needs_validation_md": "full NEEDS-VALIDATION.md text",
  "counts": {"confirmed": 0, "needs_validation": 0, "rejected": 0, "units_covered": 0, "units_deferred": 0, "units_blocked": 0, "units_out_of_scope": 0},
  "budget_spent": 0,
  "unchecked": ["every deferred/blocked/out-of-scope unit and deployment unknown, stated plainly"]
}
```

The parent writes the three files, re-runs
`scripts/validate-findings.py`, and closes the run only when the validator
passes. If the run is `incomplete`, the report's first section states the
incomplete reason and lists the affected fingerprints and units.

## Rules

- Never present a `quick`, scoped, or incomplete run as complete coverage.
- Never rank a `needs_validation` item above a `confirmed` one — unproven
  items have no severity and no place in the priority order.
- Hardening notes (defense-in-depth, no boundary violation) go in a short
  appendix, clearly labelled as not vulnerabilities.
