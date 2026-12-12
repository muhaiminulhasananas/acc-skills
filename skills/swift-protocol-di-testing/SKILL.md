---
name: swift-protocol-di-testing
description: Make Swift code testable with small protocol seams around file system, network, clock, and other external dependencies, injected with production defaults and replaced by fakes in Swift Testing or XCTest. Use when code touches I/O or system services and its error paths need deterministic tests.
---

# Swift Protocol DI for Testing

Code that reaches directly for `FileManager`, `URLSession`, `Date()`, or a
vendor SDK can only be tested by actually doing those things — slowly,
flakily, and without the failure modes that matter. A narrow protocol at each
external boundary turns those dependencies into values a test can control.

## Design the seam

One protocol per external concern, with only the operations the code uses —
not a mirror of the whole framework API:

```swift
protocol FileStoring: Sendable {
    func read(_ name: String) throws -> Data
    func write(_ data: Data, to name: String) throws
}

protocol Clock: Sendable {
    func now() -> Date
}
```

Production implementations are thin wrappers over the real thing. Injection
happens in the initializer with production defaults, so call sites stay
clean and only tests pass substitutes:

```swift
actor DocumentSync {
    private let files: FileStoring
    private let clock: Clock

    init(files: FileStoring = DiskFileStore(), clock: Clock = SystemClock()) {
        self.files = files
        self.clock = clock
    }
}
```

`Sendable` conformance is required when seams cross actor boundaries; struct
implementations holding immutable configuration satisfy it naturally.

## Fakes over mocks

Prefer a working fake — an in-memory implementation with the same semantics —
over a mock that records calls and returns canned answers:

```swift
final class InMemoryFileStore: FileStoring, @unchecked Sendable {
    var contents: [String: Data] = [:]
    var writeError: Error?          // fault injection for error paths
    private let lock = NSLock()     // fakes get hit concurrently too

    func read(_ name: String) throws -> Data {
        lock.withLock {
            guard let data = contents[name] else { throw CocoaError(.fileReadNoSuchFile) }
            return data
        }
    }
    func write(_ data: Data, to name: String) throws {
        try lock.withLock {
            if let writeError { throw writeError }
            contents[name] = data
        }
    }
}
```

A fake lets tests assert on outcomes ("the document round-trips", "a failed
write leaves the old version intact") instead of interactions ("write was
called once"), so refactors do not break tests that still describe correct
behavior. Configurable error properties make failure paths — disk full,
corrupt file, missing container, timeout — one line to arrange. Where a fake
is genuinely impractical, a mock is acceptable; keep it at the boundary.

## What to seam, what to leave alone

Seam: file system, network, clock/time, randomness, location, notifications,
keychain, vendor SDKs, and anything slow, flaky, or permission-gated.
Do not seam: pure functions, value types, and your own domain logic — a
protocol around internal code with no external dependency is ceremony that
tests then have to maintain. If everything is behind a protocol, nothing is
actually being tested together; keep integration tests for the real wiring
of the production implementations, few and focused.

## Tests

```swift
import Testing

@Test("Sync survives a failed write without losing the previous version")
func failedWriteKeepsOldVersion() async throws {
    let store = InMemoryFileStore()
    store.contents["doc.json"] = Data("old".utf8)
    store.writeError = CocoaError(.fileWriteOutOfSpace)
    let sync = DocumentSync(files: store, clock: FixedClock(.distantPast))

    await #expect(throws: CocoaError.self) { try await sync.save(Data("new".utf8)) }
    #expect(store.contents["doc.json"] == Data("old".utf8))
}
```

Determinism is the payoff: fixed clocks, seeded randomness, in-memory files,
scripted network responses. No sleeps, no real network, no dependence on the
developer's disk. Previews use the same fakes, so SwiftUI previews show
empty, loaded, and error states without a backend.

## Contract tests

A fake that drifts from real behavior makes green tests lie. Where semantics
matter (atomic write, error kinds, ordering), run one shared test suite
against both the fake and the production implementation (in a temp
directory) so divergence fails loudly.

## Pitfalls

- God protocols mirroring an entire framework; every fake must implement
  thirty methods to test one path.
- `#if DEBUG` branches instead of injection — untestable in release shape.
- Fakes that are not thread-safe while the code under test is concurrent.
- Mocking internal collaborators and asserting call counts; tests ossify the
  implementation instead of the behavior.
- Forgetting the production implementation's own integration test.

## Verification gate

- [ ] Seams only at external boundaries; protocols small and `Sendable`
- [ ] Production defaults in initializers; tests inject fakes
- [ ] Error paths arranged via fault injection, asserted on outcomes
- [ ] Clock/randomness controlled; no sleeps or real I/O in unit tests
- [ ] Contract tests keep fakes honest against production behavior
- [ ] Previews and tests share the same fakes for empty/error states

## Reference

Detailed material: `references/seam-catalog.md` — read it when implementing or reviewing in depth.
