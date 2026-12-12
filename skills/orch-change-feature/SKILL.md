---
name: orch-change-feature
description: Orchestrate changing existing, working behavior to a new specification — update tests to express the new behavior first, change implementation to match, review, and gated commit — via the shared orch-pipeline. Use when behavior is not broken but should be different; not for bug fixes or net-new capabilities.
---

# orch-change-feature: working behavior, new spec

Thin wrapper over [`orch-pipeline`](../orch-pipeline/SKILL.md). The defining
fact: nothing is broken. The current tests passing is correct, and the job is
to move both behavior and tests to a new, intended spec — which is why this
is neither `orch-fix-defect` (no bug to reproduce) nor `orch-add-feature`
(the capability exists).

## Settings

- **Size floor:** small — most tweaks touch a function or two; escalate to a
  full plan only at standard size or above.
- **Phases:** Intake → (Research only if the new behavior needs it) → light
  Plan → Implement → Review → Commit.
- **First move in Implement:** update the existing tests to assert the new
  desired behavior and watch them fail for the right reason, then change the
  implementation until they pass. Tests-first is what separates an intentional
  change from an accidental one.

## Flow

1. Restate old behavior, new behavior, and what must *not* change. Pin down
   edge cases the request glosses over (boundary values, existing data,
   callers relying on the old behavior) before editing.
2. Find every test and caller encoding the old behavior. A change that
   updates the implementation but leaves a caller assuming the old contract
   is a future defect with today's date on it.
3. **Gate 1** (when a plan/changed-test set is produced): user confirms the
   new spec as expressed in the updated tests.
4. Change implementation to green; keep the diff minimal — resist bundling
   refactors or unrelated fixes into a behavior change, they muddy review
   and rollback.
5. Review; security review if a trigger is touched.
6. **Gate 2:** confirm diff and commit message (`feat:` or `fix:`-free
   wording that says behavior changed, e.g. `feat: alert at 2 warnings`).

## Example

```text
"Alert at 2 warnings instead of 3"
→ update threshold tests to the new spec (fail: still alerts at 3)
→ change threshold logic (pass); check other callers of the constant
→ review → commit  [Gate 2]
```

## Pitfalls

- Changing code first and editing tests afterward to match whatever happened.
- Missing a second place the old behavior is encoded (config default, docs,
  another service's expectation).
- Silent contract break for external callers: if the behavior is an API,
  versioning/deprecation is part of the change, not an afterthought.
- "While I'm here" refactors that make the behavior diff unreviewable.

## Verification gate

Updated tests demonstrably failed against old code and pass against new;
unchanged-behavior tests still pass untouched; callers/contracts checked;
gates honored; commit message states the behavior change plainly.
