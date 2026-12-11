---
name: tdd-verify
description: Phase 4 of tdd — prove the cycle: the test was watched fail, the full suite is green, the new tests carry no anti-patterns; record refactor candidates for code-review instead of refactoring inside the loop.
---

# Verify (TDD, Phase 4)

The cycle counts only when it is proved. A subagent's "success" report is never evidence — the test output is.

## Inputs

- The failing-test output from red, the implementation from green, and the full-suite output.
- The new tests, to check against the anti-patterns.

## Steps

1. **Prove red was seen.** The red phase's failure output must be on file, and it must show the test failing because the behaviour was missing — not because of a typo or a broken import. A test that was never watched fail is not evidence, and the cycle does not count.
2. **Prove green is real.** Re-run the full suite with `muse.exec` (detect the runner the same way green did: `package.json` scripts, pytest, `go test`, `cargo test`, `./gradlew test`, or whatever the repo uses) and read the full output yourself. The new test passes, and no previously-passing test broke. Never trust a summary — read the runner's own output.
3. **Check the new tests against the anti-patterns.** Any hit sends the test back to red — fix the test, not the code:
   - **Implementation-coupled:** mocks internal collaborators, tests private methods, verifies through a side channel (querying the database instead of using the interface), asserts on call counts or order. The tell: the test breaks when you refactor but behaviour has not changed.
   - **Tautological:** the expected value recomputes what the code does, a snapshot derived by hand the same way, a constant asserted equal to itself. It passes by construction and can never disagree with the code.
   - **Horizontal slicing:** tests written in bulk before the implementation, verifying imagined behaviour instead of one slice at a time. If the cycle wrote more than one test before any implementation, it was not TDD.
4. **Record refactor candidates — do not refactor.** Refactoring is not part of the loop; it belongs to the review stage. List what the cycle left behind — duplication, unclear names, awkward structure — in a short list, and hand it to `code-review` with the change. Do not clean it up here: a refactor that breaks a test is not a refactor, and a refactor done inside the loop hides whether the tests actually cover the behaviour.

## Return contract

Return to the coordinator, in a few lines:

- `cycle-proved:` yes / no — red seen, suite green, no anti-patterns. If no, which check failed and where the work went back to.
- `suite:` the final full-suite result, as the runner reported it.
- `anti-patterns:` any hits found and what happened to them — otherwise "none".
- `refactor-candidates:` the short list for code-review — otherwise "none".

## Rules

- Evidence before assertions. No claim without the output behind it.
- A cycle that fails verification is not "mostly done" — it goes back to the phase that owns the problem, and the loop continues from there.
- Never refactor inside the loop, even a small cleanup. The next slice starts from verified green.
