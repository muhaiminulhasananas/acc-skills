# Rust Testing Patterns in Detail

## TDD cycle

RED: write the failing test first (`todo!()` body panics — that is the red
state, e.g. `add(a, b)` asserted before implementation). GREEN: smallest
implementation that passes. REFACTOR: clean up with tests green. Step order:
name the behaviour, write the test at the right level (unit for logic,
integration for public API), watch it fail for the right reason, implement,
refactor, check coverage with cargo-llvm-cov (target 80%+ general).

## Unit tests

Colocated `#[cfg(test)] mod tests { use super::*; … }` — access to private
items, compiled only under test. Constructors returning `Result` are tested
both ways: `User::new("Alice", "alice@example.com").unwrap()` fields match;
invalid email (`"not-an-email"`, missing `@`) is `Err`. Assertion macros:
`assert!`, `assert_eq!`/`assert_ne!` (print both sides), `assert!(matches!
(err, ConfigError::ParseError(_)))` for enum shape, float comparison via
epsilon (`(0.1 + 0.2 - 0.3).abs() < f64::EPSILON`) never `assert_eq!` on
floats. Tests may return `Result<(), Box<dyn Error>>` and use `?` — cleaner
than unwrap chains for fallible setup; note `#[should_panic]` cannot combine
with `Result`-returning tests.

## Error and panic testing

Prefer asserting `Result::is_err()` / exact error variant over
`#[should_panic]`; panic tests are for contract violations (indexing,
invariant breaks). When used, always `#[should_panic(expected = "index out
of bounds")]` with a message substring — a bare `#[should_panic]` passes if
the code panics for the wrong reason in setup.

## Integration tests

`tests/` directory, one file per feature area (`tests/api_test.rs`), using
only the public API (`use my_crate::{App, Config}`) exactly as a consumer
would. Shared helpers in `tests/common/mod.rs`. Integration tests prove the
public surface composes; they cannot see privates — if a test needs
privates, it is a unit test in the wrong place. Binary crates: test via the
library target; keep `main.rs` thin.

## Async tests (Tokio)

`#[tokio::test]` for async bodies; build clients/fixtures with `.await`.
Timeouts: wrap in `tokio::time::timeout(Duration::from_millis(100), fut)`
and assert the outcome, don't sleep-and-hope. Never `sleep()` in tests —
use channels, barriers, or `tokio::time::pause()` + advance for timer logic
(deterministic, instant). Multi-threaded flavour
(`#[tokio::test(flavor = "multi_thread")]`) only when the code under test
requires it; current-thread is faster and catches `!Send` issues earlier.
Flaky async tests usually mean real time or shared state snuck in.

## Parameterised tests and fixtures (rstest)

`#[rstest] #[case("hello", 5)] #[case("", 0)] #[case("rust", 4)]` — each case
is a named, separately reported test. `#[fixture]` functions (e.g. in-memory
test DB) inject shared setup without globals. Test helpers/builders
(`make_user(name)` deriving `name@test.com`) keep arrange sections one line;
helpers live in the test module, not production code.

## Property-based testing (proptest)

State invariants, generate inputs: sorting preserves length and produces
ordered output for `prop::collection::vec(any::<i32>(), 0..100)`; round-trip
properties (encode→decode = identity); parser never panics on arbitrary
bytes. Custom strategies compose domain-valid inputs, e.g. an email strategy
mapping `(user, domain)` to `user@domain.com`, then assert construction
succeeds. Shrinkage gives minimal failing cases — commit them as regression
unit tests. Bound case counts in CI for speed; raise locally when hunting.

## Mocking (mockall)

Mock at trait boundaries: `#[automock]` on `UserRepository`
(`find_by_id`, `save -> Result<(), StorageError>`), set expectations with
predicates (`predicate::eq`), inject `Box::new(mock)` into the service.
Test both success and storage-error paths. Don't mock what you don't own
without a wrapper trait; don't mock pure functions — call them. Over-mocking
tests the mock; prefer fakes (in-memory impl) when behaviour matters.

## Doc tests

Executable examples in `///` comments run under `cargo test --doc`:
`use my_crate::add; assert_eq!(add(2, 3), 5);`, error examples asserting
`parse_config("}{invalid").is_err()`. Doc tests are documentation that
cannot rot — every public API example should be one. Hidden setup lines
(`# ` prefix) keep examples readable.

## Benchmarks (Criterion)

`benches/` with `criterion_group!`/`criterion_main!`, `black_box` inputs and
outputs so the optimiser can't delete the work (`fibonacci(black_box(20))`).
Benchmarks are not tests: run deliberately, compare against a saved baseline,
beware noisy CI numbers. `harness = false` in `Cargo.toml` for Criterion
bench targets.

## Coverage

Install `cargo install cargo-llvm-cov` (or `taiki-e/install-action` in CI).
`cargo llvm-cov` summary · `--html` report · `--lcov > lcov.info` for CI
upload · `--fail-under-lines 80` gate. Targets: critical business logic
100%, public API 90%+, general code 80%+. Coverage finds untested code; it
does not prove assertions are meaningful — pair with mutation thinking
("if I broke this line, would a test fail?").

## Commands

```bash
cargo test                     # everything
cargo test -- --nocapture      # show println! output
cargo test test_name           # filter by substring
cargo test --lib               # unit only
cargo test --test api_test     # one integration file
cargo test --doc               # doc tests only
cargo test --no-fail-fast      # run all despite failures
cargo test -- --ignored        # ignored (slow) tests
```

`#[ignore]` for slow/network tests, run explicitly in a separate CI job —
never silently delete coverage by ignoring.

## CI shape

checkout → stable toolchain (`dtolnay/rust-toolchain@stable`) →
`cargo fmt --check` → `cargo clippy -- -D warnings` → `cargo test` →
coverage via cargo-llvm-cov with `--fail-under-lines 80`. Cache registry and
target dir keyed on `Cargo.lock`. Pin actions by version at minimum.

## Best practices / anti-patterns

One behaviour per test, named for the behaviour (`rejects_email_without_at`)
· arrange/act/assert visible · no shared mutable state between tests (they
run in parallel threads) · temp dirs/files per test, cleaned up · seed any
randomness · `#[should_panic]` without `expected` · `sleep()` synchronisation
· asserting on `Debug` strings of internals · testing the framework ·
snapshot tests nobody reads before accepting.
