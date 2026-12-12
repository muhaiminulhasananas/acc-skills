---
name: orch-add-feature
description: Orchestrate adding a brand-new capability end to end — research existing solutions, plan thin slices, TDD implementation, review with security pass when triggered, and gated commit — via the shared orch-pipeline. Use when the requested behavior does not exist yet; not for fixing broken behavior or altering existing behavior.
---

# orch-add-feature: net-new capability, gated

Thin wrapper over [`orch-pipeline`](../orch-pipeline/SKILL.md). Choose this
operation only when the capability genuinely does not exist. If it exists and
is broken, that is `orch-fix-defect`; if it exists and should behave
differently, `orch-change-feature`. The distinction matters because each has
a different first move and a different test strategy.

## Settings

- **Size floor:** standard — research and plan run unless the feature is
  clearly small (one file, no new contract, no ambiguity).
- **Phases:** Intake → Research → Plan → Implement → Review → Commit.
  No Scaffold phase; that belongs to MVP bootstrapping.
- **First move in Implement:** write new failing tests describing the new
  behavior, then build to green, slice by slice.

## Flow

1. Classify size (pipeline Step 0) and state it.
2. Research before inventing: existing code, maintained libraries, vendor
   docs. A feature that duplicates a library you already depend on is a
   liability, not an achievement.
3. Plan as thin vertical slices — each slice usable/verifiable on its own,
   ordered so the riskiest unknown is retired early. **Gate 1:** user
   approves the task list before code.
4. TDD each task. New behavior gets new tests; do not weaken existing tests
   to make room — if an existing test contradicts the feature, that is a
   design question to surface, not an edit to sneak through.
5. Review the diff; add security review if the feature touches auth, input,
   queries, paths, external APIs, crypto, or secrets.
6. **Gate 2:** diff summary and `feat:` commit message(s) confirmed by the
   user before committing.

Small/trivial features collapse toward Implement → Review → Commit, but the
gates that remain still bind.

## Example

```text
"Add OAuth2 login"
→ research existing auth in repo + maintained libraries
→ plan: provider config, callback route, session linking, tests  [Gate 1]
→ TDD each slice; security review (auth path)
→ commit feat: add OAuth2 login  [Gate 2]
```

## Pitfalls

- Building the whole feature before the first test or first runnable slice.
- Scope creep mid-implementation without returning to Gate 1.
- Adding a dependency for a trivial helper, or hand-rolling auth/crypto that
  a maintained library already solves.
- Declaring done with the happy path only: error, empty, and unauthorized
  paths are part of the feature.

## Verification gate

Approved plan followed or deviations re-approved; new tests failed before and
pass now; existing suite still green; security review done if triggered;
commit confirmed at Gate 2 and scoped to the feature.
