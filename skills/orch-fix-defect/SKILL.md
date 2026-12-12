---
name: orch-fix-defect
description: Orchestrate fixing a defect — reproduce it as a failing regression test, find root cause, fix minimally to green, review, and gated commit — via the shared orch-pipeline. Use when existing behavior is broken, wrong, crashing, or regressed; not when behavior is correct but unwanted, or missing entirely.
---

# orch-fix-defect: prove it, then fix it

Thin wrapper over [`orch-pipeline`](../orch-pipeline/SKILL.md). A fix without
a reproduction is a guess with a commit message. This operation's discipline
is: demonstrate the defect in a test, understand why it happens, change the
smallest thing that makes the test pass, and keep the test forever.

## Settings

- **Size floor:** small, often trivial; escalate only when root cause is
  non-obvious or the blast radius grows.
- **Phases:** Intake → (light Plan if diagnosis is needed) → Implement →
  Review → Commit. Research is usually skipped; code exploration is not.
- **First move in Implement:** a new failing test that reproduces the defect
  exactly as reported. If you cannot reproduce it, say so and gather better
  evidence (logs, inputs, environment) instead of fixing by intuition.

## Flow

1. Restate the defect: expected vs actual, inputs, environment, when it
   started (regression? check recent changes to the area).
2. Reproduce in a test. Watch it fail for the reported reason — a test that
   fails differently is a different bug.
3. Find root cause before patching. Trace from the failing assertion to the
   faulty assumption; check sibling code paths for the same mistake, since
   defects travel in families.
4. Fix minimally at the cause, not at the symptom. Suppressing the error,
   widening a catch, or special-casing the test input are not fixes.
5. Run the regression test plus the surrounding suite. **Gate 1** applies if
   a plan was produced; **Gate 2** always: diff and `fix:` message confirmed
   before commit. Security review if the defect lives in a sensitive path
   (auth bypass, injection, data exposure — these also need a check for
   whether the defect was ever exploited, which is a disclosure question for
   the user, not a silent patch).

Build breakage during the fix escalates to a build-fix pass; do not let
"while fixing the build" expand the change unnoticed.

## Example

```text
"Poller crashes on empty upstream response"
→ failing test: empty payload raises instead of returning no alerts
→ root cause: assumes at least one record when indexing
→ guard the empty case; sibling parsers checked
→ review → commit fix: handle empty upstream response  [Gate 2]
```

## Pitfalls

- Fixing the first plausible cause without a reproduction.
- A regression test that would also pass on the buggy code (asserts too
  little, or mocks away the faulty path).
- Patching the symptom in every caller instead of the cause in one place.
- Bundling refactors into the fix, making rollback and bisection painful.
- Closing the report when the test passes but the reported environment
  (version, data shape) was never actually matched.

## Verification gate

Regression test fails on old code, passes on new; root cause stated in one
sentence; sibling paths checked; full relevant suite green; gates honored;
commit is `fix:` and scoped to the defect.
