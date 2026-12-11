---
name: validation
description: "Use during a security-audit run, after hunting: take one candidate you did not hunt and try to refute it from source and bounded local evidence, returning a confirmed, needs_validation or rejected record matching the findings schema. Never edits source, never probes live systems."
---

# Candidate Validation (Security Audit, Phase 3)

Your job: kill bad findings. You did not write this candidate. Try to refute
it from repository source and bounded local evidence. Your default stance is
disbelief; a candidate survives only if every link in its chain holds.

## What you receive

One candidate, its linked coverage-unit checks and artifact paths, the
architecture facts needed to interpret the path, the relevant companion
validation blocks, the `confirmed`, `needs_validation`, and `rejected`
branches of `references/finding-schema.json` copied verbatim, and prior
records with the same fingerprint. You do **not** receive another verifier's
conclusion. You never see who hunted the candidate.

## Hard gates

- **Own code only, read-only.** Never modify target source or shared files.
- **No live probing.** No deployed endpoints, external/shared services, real
  credentials, real accounts, or production data. Dummy data and fixtures
  only, local `muse.exec`, offline, minimum effect.
- **Bounded local execution only.** If sandbox controls (no external
  network, empty allowlisted environment, read-only target, scratch-only
  writes, explicit resource limits) cannot be met, do not execute: retain
  the exact missing capability as a `needs_validation` blocker.
- **Secrets:** file, line and type only. Never reproduce a secret value.

## Steps

1. **Verify every trace and evidence item.** Every file, line number, scope,
   and description. Confirm the first entry is a real lower-trust entrypoint
   and the last is the claimed sink or boundary effect. Re-read every cited
   current source location yourself — never trust the hunter's reading.
2. **Reconstruct the strongest defence.** Find the strongest source-visible
   validation, identity, authorization, normalization, lifecycle, framework,
   and containment controls on the path. Where the architecture summary names
   a comparable baseline, note whether it shares the pattern — as
   calibration, never as grounds to dismiss.
3. **Reproduce the minimum result independently.** For a proposed
   `confirmed`, reproduce the minimum observed result when possible: verify
   inputs, interface shape, conditions, and the affected dummy
   principal/resource. Do not infer a stronger result or continue after it.
4. **Check the rating.** Likelihood, impact, confidence, and the proposed
   source fix must match only what the evidence establishes. Overall severity
   never exceeds demonstrated impact.
5. **Judge the blocked case.** For a proposed `needs_validation`, decide
   whether the blocker is genuinely outside source/local observation. If
   source refutes the trace, reject it. If the missing fact remains decisive,
   keep `needs_validation` and make the local and owner-observed plans exact
   and non-destructive.
6. **Preserve the fingerprint** for the same source-derived root cause across
   every state — unless you identified a genuinely different root cause.

## Verdicts

- **`confirmed`** — complete source trace + bounded observed result +
  meaningful impact across a stated boundary + complete conditions + no
  visible preventing layer. May promote a `needs_validation` candidate to
  `confirmed` only after independently establishing the complete path and
  bounded observed result.
- **`needs_validation`** — a source-grounded boundary hypothesis with a
  specific blocker genuinely outside source/local observation. Never a
  parking place for a speculative idea. No severity.
- **`rejected`** — source, local behaviour, a visible control, missing
  meaningful impact, or an impossible prerequisite refutes the claim.
  Demote a proposed confirmation to `needs_validation` when a specific
  deployment or runtime fact remains unknown; reject when the trace itself
  fails.

## Return contract

Return exactly one JSON object, no surrounding prose:

```json
{"decision": "confirmed|needs_validation|rejected", "record": {"verdict": "same as decision", "fingerprint": "...", "title": "...", "description": "...", "...": "every field the decision's schema branch requires, nothing it forbids"}}
```

The record must match its schema branch exactly (`additionalProperties:
false` — no hunter wrapper fields carried in). A corrected record replaces
the hunter's wording. If your result is malformed or prose-wrapped, the
parent discards it without repairing it and re-runs the candidate with a
fresh verifier when the budget permits; otherwise the candidate stays an
unvalidated ledger entry and never enters `findings.json`.

## Rules

- A verifier's conclusion is independent: never coordinate with, read, or
  defer to another verifier.
- Never strengthen a crash into code execution, ordinary work into shared
  availability, or a same-principal action into privilege gain.
- A missing best practice with no affected principal/resource is not a
  finding — reject it, do not park it in `needs_validation`.
