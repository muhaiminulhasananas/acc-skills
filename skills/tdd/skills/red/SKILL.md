---
name: tdd-red
description: Phase 2 of tdd — write one failing test for the current slice: behaviour through the public interface, expected values from an independent source of truth, mocking at system boundaries only, and watch it fail for the right reason.
---

# Red (TDD, Phase 2)

Write one minimal test showing what should happen — then watch it fail. If you did not watch the test fail, you do not know if it tests the right thing.

## Inputs

- The current slice and its agreed seam, from slicing.
- The codebase: the seam's public interface, existing test patterns, the test runner.

## Steps

1. **Write ONE test for this slice only.** Clear name, tests real behaviour, one thing per test. A good test reads like a specification: "user can checkout with valid cart" tells you exactly what capability exists, and it survives refactors because it does not care about internal structure. It describes WHAT, not HOW, and has one logical assertion.
2. **Expected values come from an independent source of truth.** A known-good literal, a worked example, the spec. Never recompute the expected value the way the code does, never assert a constant against itself, never derive a snapshot by hand the same way the code produces it — a test that passes by construction can never disagree with the code. `expect(calculateTotal([{price: 10}, {price: 5}])).toBe(15)` — the `15` is a known literal, not a recomputation.
3. **Verify through the interface, never around it.** Do not query the database to check a save — retrieve through the interface (`getUser` after `createUser`). Do not mock internal collaborators, test private methods, or assert on call counts or order. The tell of a bad test: it breaks when you refactor but behaviour has not changed.
4. **Mock at system boundaries only.** External APIs (payment, email), databases (prefer a test DB), time and randomness, file system (sometimes). Never mock your own classes, internal collaborators, or anything you control. Design for mockability at the boundary: pass external dependencies in (dependency injection) instead of creating them inside, and prefer SDK-style interfaces — one specific function per external operation — over a generic fetcher with conditional logic inside the mock.
5. **Run it and watch it fail.** Run the single test with `muse.exec` and read the full output. It must fail — and it must fail for the right reason: the feature is missing, not a typo in the test. If it fails the wrong way, fix the test. If it passes immediately, the test is wrong: it does not cover the new behaviour. Rewrite it until it fails.
6. **Bug-fix variant.** For a bug, the failing test IS the reproduction: write it from the bug report before touching any code. The test fails because the bug exists; when it passes, the bug is fixed.

## Return contract

Return to the coordinator, in a few lines:

- `test:` file and test name.
- `failure:` the failure output (the proof it fails) — and why it fails for the right reason.
- `boundaries mocked:` which system boundaries were mocked, and why — otherwise nothing.

## Rules

- One test per cycle. A second test belongs to the next cycle, after this one is green.
- A test that passes on the first run is not a red — rewrite it.
- Never write production code in this phase. Not a line.
