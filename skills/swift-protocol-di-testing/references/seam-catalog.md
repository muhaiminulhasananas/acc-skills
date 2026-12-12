# Seam Catalog (swift-protocol-di-testing reference)

## Standard seams and fake designs
| Boundary | Protocol shape | Fake |
| --- | --- | --- |
| File system | container URL, read/write/exists | in-memory dictionary + fault injection |
| Network | `data(for:) async throws -> (Data, Response)` | scripted responses/errors queue |
| Clock | `now() -> Date`, sleep | fixed/advanceable clock |
| Randomness | `next() -> UInt64` / UUID maker | seeded generator |
| Keychain | save/load/delete by key | dictionary fake |
| Notifications | schedule/cancel | recording fake |
| Location | current location stream | scripted locations |
| Bookmark/security scope | save/load bookmark data | dictionary fake |
| Vendor SDK | only operations used | fake with same error kinds |

Keep each protocol to the operations actually used. A protocol mirroring
all of `FileManager` or `URLSession` forces every fake to implement a
framework.

## Production implementations
Thin wrappers: `DefaultFileAccessor` over `Data(contentsOf:)` /
atomic `write`, container URL via `FileManager` ubiquity/app-group APIs,
system clock over `Date()`. Thin means testable by one integration test in
a temp directory; logic belongs in the consumer, tested against fakes.

## Injection patterns
- Initializer injection with production defaults (preferred): call sites
  clean, tests explicit, previews inject fakes.
- Environment injection in SwiftUI for app-wide services.
- Avoid service locators/singletons for testable code; hidden dependencies
  make tests order-dependent and failures mysterious.
- Actors take seams in `init`; seams are `Sendable` so they cross isolation.

## Mock vs fake vs stub
- Stub: canned answers, no behavior. Fine for one-value dependencies.
- Fake: working in-memory implementation. Default choice; assert outcomes.
- Mock: interaction verification. Reserve for behavior that *is* an
  interaction (analytics event fired, notification scheduled).
Mixing all three in one test usually signals the seam is wrong.

## Error-path test catalogue
Missing container/file, corrupt data, disk full on write, permission denied,
network timeout, HTTP 500, malformed JSON, clock at expiry boundary,
bookmark stale. Each is one fault-injection property on the fake; each test
asserts the user-visible outcome (error surfaced, old data intact, retry
scheduled), not merely that an error was thrown somewhere.

## Swift Testing patterns
```swift
@Test("Missing container surfaces a typed error")
func missingContainer() async {
    let sync = SyncManager(fileSystem: FakeFileSystem(containerURL: nil))
    await #expect(throws: SyncError.containerNotAvailable) { try await sync.run() }
}

@Test("Round trip preserves bytes", arguments: [Data(), Data([0x00, 0xFF])])
func roundTrip(_ payload: Data) async throws { ... }
```
Parameterized tests for variants; tags/traits for slow integration tests;
confirmation for callback-based APIs. XCTest equivalents exist for all of
these where the project has not migrated.

## Contract tests
Shared suite run against fake and production implementation (temp dir):
write-then-read equality, missing-file error kind, overwrite semantics,
atomicity observation, existence checks. Divergence fails the build —
fakes must not drift into fiction.

## Concurrency notes
Fakes hit from concurrent code need internal locking or actor isolation;
`@unchecked Sendable` on a fake is a claim the lock must make true.
Deterministic concurrency tests use the fake clock and controlled
continuations rather than real sleeps.

## Anti-patterns
God protocols; mocking internal domain types; `#if DEBUG` test branches;
default arguments pointing at singletons with state; fakes that never fail;
production implementations with zero integration coverage.
