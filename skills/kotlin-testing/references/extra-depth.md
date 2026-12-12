# Extra depth: fakes vs mocks, Android/KMP, test design

## Fakes, stubs, mocks — choosing the double
Stub: canned answers. Mock: stub + interaction verification. Fake: a
working lightweight implementation (in-memory repository). Prefer fakes
for repositories/stores used across many tests — behaviour stays realistic
and tests survive refactors that change call patterns. Prefer mocks at
process boundaries (HTTP client, payment gateway) where interactions are
the contract and failure modes must be simulated. Spy only to observe a
real object you cannot otherwise instrument. A test verifying five mock
interactions and no outcome is testing the implementation's choreography;
rewrite it around observable behaviour with a fake.

## In-memory fake example
```kotlin
class FakeUserRepository : UserRepository {
    private val users = mutableMapOf<Long, User>()
    override suspend fun find(id: Long): User? = users[id]
    override suspend fun save(user: User): User {
        users[user.id] = user; return user
    }
    override suspend fun findByEmail(email: String): User? =
        users.values.firstOrNull { it.email == email }
}
```
Contract-test the fake against the real implementation with a shared
spec: same test suite runs against both, so the fake cannot drift into
behaviour production does not have.

## Multiplatform and Android notes
Kotlin Multiplatform: common tests in `commonTest` run on every target;
`expect/actual` test helpers for platform specifics; Kotest support varies
by target — verify runner availability for JS/Native before committing
the whole suite to one framework. Android: unit tests (JVM, Robolectric
where framework shadows are needed) vs instrumented tests (device/emulator,
slow, few, critical flows); coroutine tests use `runTest` with
`Dispatchers.setMain(testDispatcher)` in setup and `resetMain` after.
Compose UI tests assert semantics (text, content description, enabled)
over pixel positions.

## Test design heuristics
- Name the behaviour, not the method: "rejects expired token" survives
  renames; "testValidate2" communicates nothing.
- Arrange data through builders with defaults; the one field that matters
  for this test is the one explicitly set.
- Assert one concept; multiple assertions on one outcome object are fine,
  assertions on three unrelated outcomes are three tests.
- Boundary values: 0, 1, max, max+1, empty, single, many; time boundaries
  with injected clocks; concurrency boundaries with virtual time.
- Error messages asserted where users/callers depend on them; otherwise
  assert type/code, not prose that copy-editing will break.
- Delete tests that no longer protect behaviour (duplicated coverage of a
  removed feature); a suite nobody trusts gets ignored wholesale.

## Determinism: time, randomness, ids
Inject `Clock`/`Instant` providers, id generators, and dispatchers.
Seeded random in property tests with the seed recorded on failure.
UUID/time assertions check shape/non-null, never exact generated values.
Tests depending on execution order, wall clock, timezone, or locale are
flaky by construction — set timezone/locale explicitly where formatting
is asserted, or assert on parsed values.

## Suite performance
Profile with Gradle test reports: slowest classes first. Common causes:
integration tests in the unit source set, `Thread.sleep`, real network,
oversized fixtures, MockK relaxed mocks of huge interfaces. Parallelise
(`maxParallelForks`, Kotest parallelism config) only after isolation is
proven — parallelising shared-state tests manufactures flakes. Keep a
fast feedback subset (`--tests` patterns / tags) documented for the
inner loop.
