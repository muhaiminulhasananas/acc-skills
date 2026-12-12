---
name: kotlin-testing
description: Testing Kotlin with Kotest, MockK, coroutine test utilities, property-based and data-driven tests, and Kover coverage, following a red-green-refactor loop. Use when writing Kotlin tests or setting up test/coverage tooling.
---

# Kotlin Testing

Tests should fail for one clear reason and read as specifications. Kotest
for expressive specs/matchers, MockK for mocking (including suspend
functions), coroutine test utilities for time, property-based tests for pure
functions, Kover for coverage. Examples: [references/examples.md](references/examples.md);
build/CI: [references/build-ci.md](references/build-ci.md).

## When to use
New Kotlin functions/classes; adding coverage to existing code; property-based
testing; TDD workflow; Kover configuration; Ktor `testApplication` tests.

## Workflow (TDD where it fits)
1. Identify the target behaviour and its boundaries (what to fake).
2. Write a Kotest spec in the project's chosen style; mock dependencies
   with MockK to isolate the unit.
3. Run: **RED** — confirm failure is the missing behaviour, not setup noise.
4. Implement minimally: **GREEN**. 5. Refactor with tests green.
6. Coverage: `./gradlew koverHtmlReport`, verify thresholds (below).
Skip the RED check and you may be testing nothing — a test that never
failed proves nothing when it passes.

## Kotest spec styles — pick one per project
| Style | Shape | Fits |
|---|---|---|
| `StringSpec` | `"name" { }` | simplest, small units |
| `FunSpec` | `test("...") { }`, `context` | JUnit-like familiarity |
| `BehaviorSpec` | `given/when/then` | BDD-readable behaviour |
| `DescribeSpec` | `describe/it` | RSpec familiarity |
Consistency beats preference: one style, one assertion dialect, everywhere.
Mixing frameworks (Kotest + JUnit assertions + AssertJ) in one suite makes
every test a translation exercise.

## Matchers
Core: `shouldBe`, `shouldNotBe`, `shouldBeNull/shouldNotBeNull`,
`shouldBeEmpty/shouldNotBeEmpty`, `shouldBeSorted`, `shouldContain`,
`shouldThrow<T> { }`, collection/string/numeric matcher families,
`shouldBeFailure/shouldBeSuccess` for `Result`. Prefer specific matchers
over `shouldBe true` on a computed boolean — failure messages should name
the expected and actual values. **Custom matchers** for domain concepts
(`beActiveUser()`, `shouldBeValid()`) when the same assertion repeats:
implement `Matcher<T>` returning `MatcherResult` with a useful failure
message; a custom matcher with a vague message is worse than none.

## MockK discipline
- `mockk<Service>()`, `every { repo.find(id) } returns user`,
  `verify { repo.save(any()) }`, `verify(exactly = 0) { ... }` for
  never-called paths.
- Suspend functions: `coEvery { }` / `coVerify { }` — plain `every` on a
  suspend function is a compile/runtime trap.
- Argument capture: `slot<T>()` + `capture(slot)`, then assert on
  `slot.captured`; or `verify { save(match { it.id != null }) }`.
- Spy/partial mock: `spyk(realObject)` when most behaviour should stay real
  and one collaborator call is stubbed/verified — sparingly; a spy-heavy
  test usually signals the unit is too big.
- Relaxed mocks (`mockk(relaxed = true)`) only for incidental collaborators;
  relaxed mocks of the main dependency hide missing stubbing as nulls/defaults.
- Don't mock data classes/value objects — construct real instances.
  Don't mock what you don't own without a wrapper you control.

## Coroutines and Flow
- `runTest { }` for suspend code: virtual time, `advanceTimeBy`,
  `advanceUntilIdle`, `runCurrent` — never `Thread.sleep` in coroutine tests.
- Dispatchers: inject dispatchers into production code; in tests use
  `StandardTestDispatcher` (queued, explicit advancement — exposes ordering
  bugs) or `UnconfinedTestDispatcher` (eager — simpler, can hide races).
  Know which you chose and why.
- Flow: collect emissions (`toList()` with `take(n)` for infinite flows,
  Turbine if adopted), assert sequence and completion/cancellation;
  test that cancelling the collector job stops upstream work
  (`job.cancel()` + verify cleanup), and error propagation through `catch`.
- Parallel work: a service fetching users and products concurrently should
  be tested for both results, one failing, and cancellation of siblings
  under structured concurrency.

## Property-based and data-driven testing
Pure functions earn property tests: `checkAll(Arb.int(), Arb.string()) { ... }`
asserting invariants (reverse∘reverse = identity, sorted output is sorted
and a permutation, encode∘decode round-trips). Custom generators
(`Arb.email()`, domain `Arb` via `arbitrary { }` / `bind`) keep generated
data valid-shaped so failures are meaningful. Shrinking gives minimal
counterexamples — record the seed of any failure you fix as a regression case.
Data-driven: Kotest `withData(...)` (and `withContexts`) for input matrices
instead of copy-pasted tests; name rows so failures identify the case.

## Lifecycle, fixtures, extensions
`beforeTest`/`afterTest` (and spec-level `beforeSpec`) for setup/teardown;
prefer fresh fixtures per test over shared mutable state. Kotest extensions
(`TestListener`, project config) for cross-cutting concerns: database
cleanup (`UsersTable.deleteAll()` before each test via an extension),
testcontainers lifecycle, logging. Register project-wide config in
`AbstractProjectConfig` (parallelism, timeouts, listeners) rather than
per-spec drift. Test data via `data class` fixtures/builders with sensible
defaults and named overrides.

## Kover coverage
Gradle plugin `org.jetbrains.kotlinx.kover`; configure reports, exclusions
(generated/config), and verification rules. Targets: critical business
logic 100%, public APIs 90%+, general code 80%+, generated/config excluded.
Commands and config: reference file. Coverage finds untested branches;
it does not certify assertions exist.

## Ktor testApplication
`testApplication { application { configureRouting(); configureSerialization() };
client.get("/users") ... }` with JSON client installed; assert status and
decoded body (`shouldNotBeNull`, `shouldNotBeEmpty` on collections).
Override DI bindings with fakes; mint test tokens for authenticated routes.
(See kotlin-ktor-patterns for the full treatment.)

## Best practices
Do: tests first where design is uncertain; one spec style; `coEvery/coVerify`
for suspend; `runTest`; behaviour over implementation; property tests for
pure functions; data-class fixtures.
Don't: mix frameworks; mock data classes; `Thread.sleep` (use
`advanceTimeBy`); skip RED; test private functions directly; ignore flaky
tests (quarantine with owner, fix the race).

## Commands
`./gradlew test`, `--tests "com.example.UserServiceTest"`,
`--tests "*should reject*"`, `--info` for verbose, `koverHtmlReport` /
`koverVerify`, `detekt`, `ktlintCheck`, continuous `-t test`.

## Verification gate
- [ ] Test seen RED for the right reason; GREEN after minimal change
- [ ] Suspend/Flow tested with virtual time, no sleeps
- [ ] Mocks at boundaries only; never-called paths verified
- [ ] Kover thresholds pass; flaky tests owned, not retried silently

Additional worked material: [references/extra-depth.md](references/extra-depth.md).
