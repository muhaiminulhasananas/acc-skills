---
name: orch-refine-code
description: Orchestrate a behavior-preserving refactor — confirm the test suite is green first (adding characterization tests where coverage is thin), restructure in small verified steps, review, and gated commit — via the shared orch-pipeline. Use when structure should improve but behavior must not change; any intended behavior change belongs to orch-change-feature or orch-fix-defect.
---

# orch-refine-code: same behavior, better structure

Thin wrapper over [`orch-pipeline`](../orch-pipeline/SKILL.md). A refactor's
entire value rests on one claim — behavior did not change — and that claim is
only as good as the tests that were green before you started. This operation
exists to protect that claim.

## Settings

- **Size floor:** standard; restructures touch multiple files and deserve a
  plan even when each move is mechanical.
- **Phases:** Intake → Plan → Implement (keep green) → Review → Commit.
- **First move:** run the relevant tests and confirm green *before* touching
  code. Where coverage of the area is thin, add characterization tests first
  — tests that pin current behavior, warts included — and get those green on
  the unmodified code. No new-behavior tests belong in a refactor.

## Flow

1. Name the structural problem and the target shape: extraction, deduplication,
   dead-code removal, renaming, untangling a dependency. "Clean up" without a
   target shape becomes open-ended churn.
2. **Gate 1:** user approves the restructure plan, including what is
   explicitly out of scope.
3. Move in small steps, re-running tests after each. A step that turns tests
   red is either reverted or understood before proceeding — never carried
   forward on hope. Prefer automated refactoring tools (rename/extract in the
   IDE or language server, dead-code detectors like knip/depcheck/ts-prune)
   over hand-editing, and verify their output like any other diff.
4. If you discover a bug mid-refactor, stop and surface it. Fixing it inside
   the refactor destroys the behavior-neutral claim; it becomes a separate
   `orch-fix-defect` change, before or after, with its own test.
5. Review the diff specifically for accidental behavior change: altered
   defaults, reordered side effects, changed error messages/types, different
   handling of edge inputs. Security review if sensitive paths moved.
6. **Gate 2:** confirm and commit as `refactor:` — the message should make
   the behavior-neutral intent obvious to future bisection.

## Example

```text
"Extract the HTTP client out of poller.py"
→ suite green; characterization tests added for retry behavior
→ plan extraction  [Gate 1] → move in steps, green throughout
→ review → commit refactor: extract HTTP client  [Gate 2]
```

## Pitfalls

- Starting red: refactoring on top of failing tests, then being unable to
  attribute new failures.
- Big-bang rewrite presented as a refactor, with no intermediate green state.
- Deleting "dead" code that is reached via reflection, config, or external
  callers — dead-code tools cannot see every entry point; check before
  removing public surface.
- Renaming public API/serialized fields and calling it internal cleanup.
- Letting formatting churn across untouched files inflate the diff and hide
  the real moves.

## Verification gate

Tests green before, during (per step), and after, with no test edits except
added characterization tests that passed on original code; diff contains no
behavior change a reviewer can point to; discovered bugs reported separately;
gates honored; commit is `refactor:` and singly scoped.
