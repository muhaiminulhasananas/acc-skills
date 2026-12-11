---
name: hunting
description: "Use during a security-audit run, after recon: hunt one assigned coverage unit for vulnerabilities using the attack-class prompts, return structured candidates with a complete source trace, and let the coverage critic find the gaps. Never edits source, never probes live systems."
---

# Hunting (Security Audit, Phase 2)

Your job: take one assigned coverage unit and hunt it to a close — covered,
candidate, or blocked — with evidence a stranger could re-check. You never
decide a final verdict; validation does that. You never edit source.

## What you receive

One `coverage_id`, its surface / boundary / subsystem / attack-class block,
`starting_paths`, the threat model (`architecture.md`), the relevant companion
blocks from `references/attack-classes.md`, the budget remaining, and your
unique agent id + scratch directory. Nothing else: you do not see other
hunters' candidates or any verifier conclusion.

## Hard gates

- **Own code only, read-only.** Never modify target source or any shared file.
- **No live probing.** Never contact a deployed endpoint, external service,
  shared infrastructure, or production identity. Never use a real credential
  or production data. Local checks use dummy principals and fixtures only.
- **Bounded local execution only.** Target-controlled builds, tests, or
  fixtures may run only via `muse.exec` on the local copy, offline, with
  dummy data, and only the minimum check that settles the claim. If the
  sandbox controls cannot be met (no network isolation, no resource limits),
  do not execute: return `needs_validation` with the exact blocker.
- **Stop at the minimum effect.** A wrong return value, an unauthorized dummy
  record, a sanitizer miss, or a policy difference ends the check. Never
  continue into persistence, post-fault, or concealment material. Never
  stress availability or generate cost.
- **Secrets:** file, line and type only. Never reproduce a secret value.

## Method

### 1. Trace entrypoint → sink

From `starting_paths`, follow the input from its lower-trust entrypoint
through every transformation and stored/derived copy to the sink. Record the
strongest source-visible control on the path (validation, auth, encoding,
tenant scoping, framework guard). A candidate without a complete trace is
not a candidate.

### 2. Apply the attack-class prompts

Use the assigned attack-class block plus its companion `Core discipline`,
`Universal moves`, and `Validation rules` from
`references/attack-classes.md`. Hunt the class as written: what invariant
must hold, what breaks it, what the minimum observable violation looks like.
Check parallel paths to the same effect and lifecycle modes (create / read /
update / delete, migration, rollback, restore) where the interface accepts them.

### 3. Variant sweep

When a proposed high or critical candidate reveals a reusable root cause,
search paths owned by your assigned coverage unit for lexical, structural,
and logical variants. Consolidate one root cause into one candidate with the
strongest complete trace; establish each variant's conditions and impact
independently. Do not investigate units owned by another hunter. A variant
with no current coverage unit goes in `uncovered`.

### 4. Candidate gate — every candidate must pass all of these

1. Complete repository-relative source trace + evidence for the claimed root
   cause, including the strongest source-visible control.
2. For a proposed `confirmed`: a bounded local observed result, meaningful
   impact across a stated boundary, complete conditions, no visible
   preventing layer.
3. Do not strengthen a crash into code execution, ordinary work into shared
   availability, or a same-principal action into privilege gain.
4. If a required fact is not source-visible or locally observable, propose
   `needs_validation`: exact blockers, no severity, no speculative completion.
5. A missing best practice with no affected principal/resource is excluded
   or `hardening`, not a finding. A candidate disproved by source is not
   `needs_validation` — it is nothing.
6. One stable fingerprint per root cause, matching
   `^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$`, with no line, wave, agent, severity,
   or verdict in it. Same root cause, same fingerprint, every time.
7. Return an empty `candidates` array when nothing survives. An empty result
   is a successful hunt, not a failure.

### 5. Severity discipline (proposal only — validation decides)

Overall severity never exceeds demonstrated impact. Use the main skill's
anchors (critical / high / medium / low / informational). If the concrete
damage cannot be stated, the severity is lower than it feels.

## Return contract

Return exactly one JSON object, no surrounding prose:

```json
{
  "units": [{"coverage_id": "assigned id", "disposition": "covered|candidate|blocked", "reviewed_paths": ["repo/relative/path"], "checks": [{"agent_id": "your canonical id", "reviewed_paths": ["..."], "invariant": "specific control checked", "method": "source|local", "result": "what source or the bounded check established", "artifact": null}], "candidate_fingerprints": [], "unresolved": []}],
  "candidates": [{"proposed_verdict": "confirmed|needs_validation", "fingerprint": "...", "title": "...", "description": "...", "root_cause": "...", "intended_behavior": "...", "trace": [{"kind": "entrypoint|propagation|sink", "file": "...", "line": 1, "scope": "...", "description": "..."}], "evidence": ["..."], "conditions": ["..."], "execution": "target-neutral description of the bounded local check already performed", "remediation": "narrowest source fix + regression test (proposal only)", "severity": "critical|high|medium|low|informational", "confidence": "high|medium|low"}],
  "hardening": ["concrete non-finding note"],
  "uncovered": [{"surface": "...", "boundary": "...", "subsystem": "...", "attack_class": "...", "starting_paths": ["..."], "reason": "why this needs its own coverage unit"}]
}
```

For `proposed_verdict: "needs_validation"`, use `claimed_root_cause`,
`blockers`, and `validation_plan` (`local` and/or `deployment` steps)
instead of `root_cause`, `execution`, `remediation`, `severity`, and
`confidence`. Every assigned coverage id appears exactly once in `units`.
A `covered` unit needs nonempty `reviewed_paths` and `checks`, no unresolved
fact, no candidate. A `candidate` unit carries linked fingerprints. A
`blocked` unit is a partial review with nonempty paths/checks and unresolved
facts but no fingerprint. All paths repository-relative, never absolute.

## Coverage critic (parent dispatches after each wave)

The parent also runs one fresh coverage critic per wave. It receives
`architecture.md`, the full ledger, current candidate fingerprints, and the
prior-ledger gap summary; it reads source, writes nothing, runs nothing, and
returns `missing_units`, `reassign_ids`, `resolved_prior_leads`, and `stop`.
It proposes coverage, never findings. The parent accepts or rejects each
proposed unit, derives canonical ids, deduplicates, and validates the ledger
before another assignment. In `standard`/`deep`, waves repeat until the
post-wave critic and then a distinct final-clean critic both return no
accepted work. In `quick`, exactly one wave + one final critic; accepted
discoveries become `deferred` units. An early stop marks untouched units
`deferred` with the reason — never as covered.

## Rules

- Never use another hunter's candidate as an exemplar — it anchors the hunt.
- A deployment, browser, provider, broker, OS, proxy, package, secret, or
  identity fact outside source is not proof either way.
- Record the exact input, command, limits, and minimum result for every
  local check; record only allowlisted variable names and safe non-secret
  values, never the ambient environment or credentials.
