---
name: tdd-green
description: Phase 3 of tdd — write the smallest code that makes the failing test pass, nothing speculative, then run the full test suite and confirm everything is green.
---

# Green (TDD, Phase 3)

Write the smallest code that makes the test pass. Nothing speculative, nothing "while I'm here". Resist the urge to build the general solution — the next test will ask for it if it is needed.

## Inputs

- The failing test from red, and the proof it failed for the right reason.
- The codebase: the seam's implementation area, existing patterns.

## Steps

1. **Write the minimum.** Only enough code to pass the one failing test. Do not anticipate future tests, do not add speculative features, do not tidy unrelated code. If the honest minimum is ugly, write it ugly — cleaning it up belongs to the review stage, not this cycle.
2. **Run the FULL suite, not just the new test.** Detect the runner from the project (`package.json` scripts, pytest, `go test`, `cargo test`, `./gradlew test`, or whatever the repo uses) and run it with `muse.exec`. Read the full output. Everything must be green: the new test passes AND nothing else broke. If the suite was already red before this cycle, say so plainly — green means the new test passes and no previously-passing test broke.
3. **If it is still red, take one more minimal step.** Read the failure, change the smallest thing that could fix it, re-run. Never jump to the general solution because one test is stubborn. If two minimal steps do not fix it, the test or the slice is wrong — send it back to red (fix the test) or slicing (re-cut the slice), with one line saying why. Do not keep pushing code at a confused test.

## Return contract

Return to the coordinator, in a few lines:

- `implemented:` what was written, and where — one line.
- `suite:` the full-suite result (pass count / fail count, or the runner's summary) — the output itself, not a claim about it.
- `sent-back:` if the test or slice was sent back, why — otherwise nothing.

## Rules

- Minimal means minimal. Code that no failing test asked for does not get written.
- Never skip running the full suite. A new test passing while an old one breaks is not green.
- Never refactor in this phase. Cleaning up is the review stage's job — verify records it.
