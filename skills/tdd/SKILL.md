---
name: tdd
description: "Test-driven development — red-green-refactor done slice by slice: agree the seams, write the failing test first, implement the minimum, verify with evidence. Use when the user wants to build features or fix bugs test-first, mentions 'red-green-refactor', or wants integration tests. Do NOT use for throwaway prototypes, generated code, or config files — and even then, ask first."
---

# Test-Driven Development (Muse)

TDD is the red → green loop, done one vertical slice at a time. This skill is the reference that makes the loop produce tests worth keeping: what a good test is, where tests go, the anti-patterns, and the rules of the loop. Every section applies on every cycle: consult them before and during the loop, not after.

The two laws that govern everything:

- **No production code without a failing test first.** Code written before the test gets deleted, not adapted.
- **A test never watched fail is not evidence.** If you did not see it fail for the right reason, you do not know what it tests.

## The loop — one agent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Slicing | `skills/slicing/SKILL.md` | Split the work into vertical slices, agree the seams with the user |
| 2. Red | `skills/red/SKILL.md` | Write one failing test for the current slice — good-test rules, mocking at boundaries only |
| 3. Green | `skills/green/SKILL.md` | Minimal implementation to pass, then the full suite |
| 4. Verify | `skills/verify/SKILL.md` | Prove the cycle: red was seen, suite is green, no anti-patterns; record refactor candidates |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents do not inherit context). Phases run in order; after verify, loop back to slicing for the next slice. Stop when every slice is verified — not before.

## Seams: where tests go

A **seam** is the public boundary you test at: the interface where you observe behaviour without reaching inside. Tests live at seams, never against internals. **Test only at pre-agreed seams** — slicing writes them down and confirms them with the user before any test is written. Agreeing the seams up front is how testing effort lands on the critical paths and complex logic instead of every edge case.

## Refactoring is not part of the loop

Refactoring belongs to the review stage, not the red → green cycle. Verify records refactor candidates (duplication, unclear names, awkward structure) and hands them to `code-review` — it never refactors inside the loop. Note: superpowers' test-first phase refactors inline; that is the other convention. When this skill runs the loop, this skill's rule governs — do not mix the two in one run.

## Use instead

| When the task is… | Use |
|---|---|
| A whole feature build — brainstorm, plan, implement, verify, finish | `superpowers` (its test-first phase runs the loop; this skill is the deep reference when the loop needs test design) |
| Reviewing a diff, or the refactor stage after the loop | `code-review` |
| Writing habits while coding — simplicity, surgical changes, verification | `karpathy` |
| Android-specific test setup (Hilt, Roborazzi, emulator) | `android-development` (testing phase) |
| A one-line fix with nothing at stake | No skill — just do it and say what you did |

## Rules that never bend

- **Red before green.** Write the failing test first, then only enough code to pass it. Don't anticipate future tests or add speculative features.
- **One slice at a time.** One seam, one test, one minimal implementation per cycle. Work in vertical slices — one test → one implementation → repeat — each test a **tracer bullet** that responds to what the last cycle taught you. Never write all tests first, then all implementation: bulk tests verify imagined behaviour.
- **Expected values come from an independent source of truth.** A known-good literal, a worked example, the spec — never recomputed the way the code computes it.
- **Mock at system boundaries only.** External APIs, databases (prefer a test DB), time/randomness, file system (sometimes). Never mock your own classes or internal collaborators.
- **Verify with evidence, not claims.** Every cycle ends with real test output read in full. A subagent's "success" report is never evidence on its own.
- **User instructions take precedence.** Only skip these steps when the user explicitly told you to.
