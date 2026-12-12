---
name: intent-driven-development
description: Turn ambiguous or high-impact changes into scoped, observable acceptance criteria before or alongside implementation. Use to clarify a feature, define acceptance criteria, de-risk security/data/migration/integration work, or prepare a handoff brief for another agent or team.
---

# Intent-Driven Development

Most rework comes from building the wrong thing precisely. This skill
converts intent into criteria a third party could verify, sized to the
risk: a two-line capture for a small feature, a full brief when security,
data, or migrations are involved.

## Operating rules

1. **Inspect before asking.** Read the repo, docs, schemas, and existing
   tests for technical facts. Questions should be about intent, not
   things the codebase already answers.
2. **Never infer business rules from code.** Current behavior may be a
   bug, a legacy compromise, or a compliance requirement — code cannot
   tell you which. Business constraints are supplied by people or marked
   as assumptions.
3. **Ask only what changes the outcome.** Group short questions; every
   question should be one whose answer alters scope, behavior, or safety.
4. **Do not block by default.** Clear, low-risk requests get criteria
   recorded and implementation proceeds. Require confirmation only when
   an unresolved decision could cause harm, data loss, or expensive rework.
5. **No secrets or personal data** in criteria, examples, or fixtures.
6. **Tests are evidence, not truth.** Name the verification method and
   what it actually proves; manual/human judgment is a legitimate method
   when labeled as such.
7. Save a brief to a file only when asked or when the repo has an
   established place for it; do not invent process artifacts.

## Choose the depth

**Quick capture** (low/moderate risk): goal in one sentence, in/out of
scope, assumptions, 3–7 acceptance criteria with verification methods,
blocking questions if any.

**Full acceptance brief** (security, auth, persistent data, migrations,
external APIs, compliance, cross-team handoff): add context (current
behavior, contracts), a risk review across the dimensions that actually
apply, boundary cases, rollout/rollback considerations, and a
verification plan with safe environments for risky checks.

**Existing spec review:** do not restart discovery. Audit the spec for
missing scope boundaries, unsafe assumptions, contradictions, and
unverifiable statements; return corrected/supplemental criteria.

## Writing criteria that can fail

Each criterion states: starting condition, single trigger, expected
observable result, prohibited side effect where meaningful, verification
method, and priority (required / important / optional). Ban vague words
— "correctly", "secure", "fast", "robust" — unless replaced with
observable evidence or explicitly marked as human judgment.

Weak: "Export should work correctly and securely."

Strong:

```markdown
### AC-001: CSV export contains only the caller's rows
- Scenario: authenticated user with 3 visible rows; another tenant has 5
- Action: click "Export CSV"
- Expected: download with header [id, name, created_at] and exactly the
  caller's 3 rows
- Must not: include internal fields or other tenants' rows
- Verification: integration test with two seeded tenants + manual
  spot-check of the file
- Priority: Required
```

Cover only relevant boundaries: empty states, permission edges,
concurrency, partial failure, migration of existing data, compatibility
with current clients. A criterion for every imaginable edge dilutes the
ones that matter.

## Workflow

1. **Goal and risk:** observable outcome, actors affected, worst credible
   failure, applicable risk dimensions.
2. **Context:** current behavior, conventions, contracts, existing
   verification infrastructure and realistic commands.
3. **Scope:** in, out, assumptions, blocking decisions.
4. **Criteria:** written as above, prioritized.
5. **Present and proceed:** clarification request → present brief and ask
   only blocking questions. Implementation request without blockers →
   summarize criteria briefly and build. Handoff → include enough
   context that the receiver needs no archaeology.
6. **Revision:** if a criterion proves impossible mid-implementation,
   mark it revised with the reason, update scope/verification, and note
   it in a revision log — never silently drop or weaken it.

## Handoff quality bar

A handoff states phase status honestly (blocked/pending/done, with the
evidence for "done"), the next action, its prerequisite, and how
completion will be checked. "Phase A complete" without the approval or
test result that proves it is a claim, not a status.

## Verification gate

- [ ] Goal is an outcome, not an implementation choice
- [ ] Scope explicit, including named exclusions; assumptions listed
- [ ] Every required criterion is observable with a named verification method
- [ ] Business constraints supplied or flagged — none inferred from code
- [ ] Blocking questions limited to safety/correctness decisions
- [ ] Risky verification specifies a safe environment; no secrets included

## Pitfalls

- Criteria that restate the implementation ("uses a queue") instead of
  the behavior ("acknowledges within 200 ms, processes exactly once").
- Asking twenty preference questions to avoid making a judgment call.
- Writing a full brief for a trivial change, or a quick capture for a
  data migration — depth must match risk.
- Treating the brief as frozen; intent clarifies during building, and
  the revision log is how that stays honest.

## Reference files

Load the reference that matches the sub-task; the main skill above is the map, these carry the depth.

- `references/brief-template-and-rubric.md`
- `references/worked-examples.md`
- `references/handoff-reconciliation-and-rules.md`
