---
name: cpp-testing
description: Write, fix, and organize C++ tests with GoogleTest/GoogleMock and CMake/CTest, including coverage, sanitizers, and flaky-test diagnosis. Use only for C++ test work, test configuration, or failing/flaky test investigation.
---

# C++ Testing

Testing modern C++ with GoogleTest/GoogleMock under CMake/CTest — plus the sanitizers and habits that catch what assertions can't: memory errors, undefined behavior, and data races.

## Workflow

1. **Understand before writing:** what behavior is being pinned down, what's the public interface, what already has coverage. Test behavior through public APIs, not private internals.
2. **Red → green → refactor** for new behavior: failing test first (confirm it fails for the right reason), minimal implementation, then clean up with tests green.
3. **Run narrow, then wide:** the single test, its suite, then the full CTest run before declaring done.

## Writing good tests

- One behavior per test; name states it: `TEST(CartTest, RejectsNegativeQuantity)`, not `Test1` or `CartWorks`.
- Arrange–Act–Assert structure; setup shared via fixtures (`TEST_F`) only when genuinely common — over-fixtured tests hide their preconditions.
- Parameterize (`TEST_P` / `INSTANTIATE_TEST_SUITE_P`) for input tables instead of copy-pasted tests.
- Assert on outcomes and observable state, not implementation details that refactor will break.
- Death tests (`EXPECT_DEATH`) sparingly, for contract violations that must abort.
- Mocks (gmock) for collaborators at boundaries — network, clock, filesystem — not for the class under test or value types. Prefer fakes/stubs when behavior is simple; strict mocks that break on any refactor are a smell. Set expectations on interactions that matter, `NiceMock` elsewhere.

```cpp
TEST(ParserTest, RejectsTrailingGarbage) {
  auto result = Parse("42xyz");
  ASSERT_FALSE(result.has_value());
  EXPECT_EQ(result.error(), ParseError::kTrailingInput);
}
```

## CMake / CTest setup

- Link `GTest::gtest_main` (or provide your own main only if needed); register tests with `gtest_discover_tests` so each `TEST` is individually runnable and reported by CTest.
- Pin GoogleTest version per project policy (FetchContent with a fixed tag, or system package) — never floating `main`.
- Keep test targets separate from production libraries; tests link the library, never the reverse.
- Useful invocations: `ctest --test-dir build -R ParserTest --output-on-failure`, `ctest --repeat until-fail:20` for flake hunting, `--parallel` for speed (only once tests are isolation-safe).

## Sanitizers (non-negotiable for C++)

Run test suites under sanitizers in CI, at least on one configuration:

- **ASan + UBSan** together: use-after-free, overflows, signed overflow, invalid casts.
- **TSan** separately for concurrent code: data races assertions will never catch.
- **MSan** where feasible: uninitialized reads (needs instrumented deps; often impractical — note if skipped).

A test suite green without sanitizers proves less than it appears to. If sanitizers find pre-existing issues unrelated to your change, report them; don't silently suppress.

## Coverage

- Measure with gcov/llvm-cov; use coverage to find *untested behavior*, not to chase a percentage. 100% line coverage with weak assertions is theater.
- Prioritize: error paths, boundary conditions, and recently changed code. Branch coverage beats line coverage for logic-heavy code.
- New code should arrive with tests; coverage gates in CI should ratchet, not demand instant perfection from legacy code.

## Flaky tests

Flakiness is a bug in the test or the code — never "just rerun it":

1. Reproduce: repeat-run (`--repeat until-fail:N`), shuffle order (`--gtest_shuffle`), run in parallel.
2. Usual causes: shared mutable state between tests, timing/sleep dependence, unseeded randomness, filesystem/network assumptions, order dependence, data races (TSan it).
3. Fix the cause: isolate state (temp dirs, fresh fixtures), inject clocks/seeds, wait on conditions not durations.
4. Quarantine only as a temporary, tracked measure with an owner — a permanently disabled test is deleted coverage pretending to exist.

## Debugging failures

Read the first failure, not the cascade. Reproduce locally with the exact filter; add `SCOPED_TRACE` or print inputs for parameterized cases; check whether the test or the code is wrong before changing either — "fixing" a correct test to match buggy code is the worst outcome. For crashes, sanitizer output first, debugger second.

## Beyond unit tests

- **Fuzzing** (libFuzzer/AFL) for parsers and anything eating untrusted input; seed with valid samples, run in CI briefly and longer offline.
- **Property-based tests** for invariants (round-trip encode/decode, idempotence) where example tests undersample.
- **Integration tests** for real wiring (DB, files, processes) — fewer, slower, clearly separated from the unit suite so the fast loop stays fast.

## Pitfalls

- Testing privates via `FRIEND_TEST` sprawl instead of fixing the interface.
- Sleeps as synchronization.
- Mocking everything, then asserting the mocks were called — tests that mirror implementation and catch nothing.
- Ignoring sanitizer findings because "tests pass".
- One giant test binary where a crash hides all other results; discover tests individually.

## Deep reference

See `references/deep-reference.md` for worked examples, decision tables, edge cases, and verification procedures that expand this skill.
