# Worked Examples and Decision Tables (Rust Testing)

Pattern detail: `references/patterns-in-detail.md`.

## Which test level?

| Question | Level |
|---|---|
| Pure logic, parsing, calculations | Unit (`#[cfg(test)]`) |
| Public API composes correctly | Integration (`tests/`) |
| Invariant over many inputs | Property (proptest) |
| Collaborator behaviour | Mock/fake at trait boundary |
| Example in docs must stay true | Doc test |
| Speed regression | Criterion benchmark, not a test |
| Async timing/coordination | Tokio test with paused time |

## Worked example: config parser

Unit tests: valid TOML `port = 8080` parses (doc test shows this);
`}{invalid` returns `ConfigError::ParseError(_)` asserted via `matches!`;
missing file vs malformed content are distinct variants, each tested;
defaults applied for omitted optional fields. Property test: arbitrary byte
strings never panic the parser (only `Ok`/`Err`). Integration test: the
public `Config::load(path)` against a temp file. Coverage: error branches
are the point — a parser at 100% lines with only happy-path assertions is
still untested where it matters.

## Worked example: user service with repository trait

`UserService` depends on `UserRepository` (`find_by_id`, `save`).
mockall `#[automock]`: expectation `find_by_id(eq(42))` returns a user →
service returns display name; returns `None` → service returns
`NotFound`; `save` returns `StorageError` → service propagates a mapped
error, asserted exactly. One integration test with an in-memory fake
repository proves the real wiring. rstest cases cover email validation
table (valid, missing `@`, empty, unicode) as separately named cases.

## Worked example: async retry with paused time

Retry-with-backoff function: `tokio::time::pause()`, spawn the future,
advance time past each backoff step, assert attempt count and final result
— milliseconds of wall time, zero flakiness. A `timeout(100ms, …)` wrapper
test asserts the timeout branch. Real-`sleep` version of this test is the
anti-pattern: slow, flaky under CI load, and still not proof of timing.

## Debugging failing tests

Reproduce with the exact filter (`cargo test test_name -- --nocapture`);
read the panic location and both sides of `assert_eq!`; check test
isolation (parallel threads, shared files/ports/env vars); for proptest,
use the shrunk minimal case and the saved regression seed; for async, look
for real time, missing `.await`, or runtime flavour mismatch. `--no-fail-fast`
shows whether failures cluster (one root cause) or scatter.

## Edge cases

- **Features:** test feature combinations that ship (`--all-features` can
  hide a broken default build; CI matrix over feature sets).
- **Platforms:** path/line-ending assumptions; cfg-gated code needs cfg-gated
  tests or CI on that platform.
- **Unsafe code:** Miri in CI for UB detection where unsafe exists; tests
  alone don't prove soundness.
- **Snapshot tests (insta etc.):** review diffs before accepting; blind
  acceptance turns them into change-detectors that always pass.
- **Test data:** builders/fixtures over copy-pasted literals; builders make
  the one differing field visible.

## Verification gate

- [ ] Behaviour named tests at the right level; error paths asserted exactly.
- [ ] No `sleep()` synchronisation; paused time for timers.
- [ ] Property tests for invariants; shrunk regressions committed.
- [ ] Mocks only at owned trait boundaries; fakes where behaviour matters.
- [ ] Doc examples executable; coverage gate met with meaningful assertions.
- [ ] fmt/clippy/test/coverage green in CI; ignored tests run somewhere.
