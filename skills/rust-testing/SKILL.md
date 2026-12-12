---
name: rust-testing
description: Test Rust code thoroughly — unit and integration tests, error and panic paths, async tests with Tokio, property-based testing, mocking at trait boundaries, parameterized cases, and coverage that means something. Use when writing or fixing Rust tests or setting up a test strategy.
---

# Rust Testing

## Test at the level that can fail
- **Unit tests** (`#[cfg(test)]` module beside the code) for logic, edge cases, and private helpers.
- **Integration tests** (`tests/` directory, public API only) for how consumers actually use the crate.
- **Doc tests** for examples in public docs — they keep documentation honest.
Push detail down: many fast unit tests, fewer integration tests, a handful of end-to-end runs.

## Writing a good test
Arrange–act–assert with one behavior per test and a name that states it (`rejects_expired_token`, not `test_auth_2`). Assert on values and error variants, not on "did not panic." For `Result` APIs, match the specific error; for panics, `#[should_panic(expected = "...")]` with the message pinned.

```rust
#[test]
fn rejects_negative_amount() {
    let err = transfer(100, -5).unwrap_err();
    assert!(matches!(err, TransferError::NegativeAmount));
}
```

## TDD loop where it helps
Red (failing test for the next behavior) → green (smallest pass) → refactor with tests watching. Especially valuable for parsers, state machines, and bug fixes: reproduce the bug as a failing test first, then fix.

## Async tests
`#[tokio::test]` for async code; control time with Tokio's paused clock instead of real sleeps; set timeouts so a hung future fails fast instead of hanging CI. Test cancellation and error propagation, not only the happy path.

## Property-based testing
For invariants over wide input spaces (round-trips, ordering, idempotence, parser robustness), use `proptest`/`quickcheck`: state the property, let shrinking find the minimal counterexample, then pin that case as a regression test. Generators should produce valid-ish inputs, not just random bytes, or you test only the error path.

## Mocking
Mock at trait boundaries you own (define a trait for the external dependency, fake it in tests). Prefer hand-written fakes with recorded calls over heavy mock frameworks; assert on behavior and outputs, not exact call sequences, unless the sequence is the contract. Never mock the code under test.

## Parameterized cases
Table-driven tests (loop over cases or `rstest`) for input/output families; include boundary values (0, 1, max, empty, unicode) deliberately.

## Coverage with judgment
Use coverage (`cargo llvm-cov`) to find untested branches, not as a target to game. Error paths, early returns, and match arms for rare variants are where coverage earns its keep; 100% of trivial getters earns nothing.

## Pitfalls
- Tests that share mutable state or depend on execution order/filesystem leftovers; use temp dirs and isolation.
- Real network/clock/randomness in unit tests; inject or fake them.
- Asserting on formatted error strings that change with wording; match variants.
- Slow tests in the default suite; mark heavy ones `#[ignore]` with a reason and run them in CI explicitly.

## Verification gate
- `cargo test` green, including doc tests; new tests fail when the covered behavior is broken once.
- No flakiness across repeated runs (`--test-threads` variation, rerun loop).
- Bug fixes land with a regression test that fails on the old code.

## References
- `references/patterns-in-detail.md` — TDD, unit/integration/async, rstest, proptest, mockall, doc tests, Criterion, coverage, commands, CI.
- `references/worked-examples.md` — level decisions, parser/service/async examples, debugging, gate.
