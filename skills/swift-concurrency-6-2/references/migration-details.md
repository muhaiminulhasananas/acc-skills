# Migration Details (swift-concurrency-6-2 reference)

Verify setting names and availability against your Xcode/Swift version;
approachable-concurrency features are opt-in and evolve.

## The problem this solves
Pre-6.2, a `nonisolated` async function called from the main actor could
resume on a background thread, so passing main-actor state into it produced
"sending risks data races" errors in code that looked sequential:

```swift
@MainActor final class StickerModel {
    let processor = PhotoProcessor()
    func extract(_ item: Item) async throws -> Sticker? {
        guard let data = try await item.loadData() else { return nil }
        return await processor.extract(data: data)  // error pre-6.2 settings
    }
}
```
With approachable concurrency (main-actor default isolation +
nonisolated-nonsending behavior), async functions stay on the caller's actor
by default and the code above is accepted because it is actually safe.

## Settings and adoption order
1. App/executable targets first: enable main-actor default isolation and
   nonsending-by-default behavior in build settings (Xcode: Swift Compiler
   concurrency section; SPM: `SwiftSettings` in the package manifest).
2. Fix diagnostics target by target; use migration tooling where offered.
3. Library targets last and cautiously: default isolation changes public
   API contracts for consumers.
4. Remove redundant `@MainActor` annotations where defaults cover them;
   keep explicit isolation at boundaries as documentation.

## Isolated conformances in detail
```swift
protocol Exportable { func export() }

extension StickerModel: @MainActor Exportable {   // isolated conformance
    func export() { processor.exportAsPNG() }
}

@MainActor struct Exporter { var items: [any Exportable] = [] }  // OK
// nonisolated struct Exporter { ... }  // error: conformance is main-actor only
```
The compiler tracks where the conformance may be used. This replaces
`nonisolated` methods reaching into isolated state and `@unchecked Sendable`
claims. If a nonisolated consumer genuinely needs it, split the protocol
(sync requirement vs async) or move the state.

## Globals and statics
Mutable global/static state needs isolation: `@MainActor` on the type (or
default isolation) makes `static let shared` safe; otherwise the type must
be `Sendable` with internally synchronized state. Audit singletons during
migration — they are where hidden races live.

## @concurrent in detail
Requirements: containing type/function `nonisolated`, function `async`,
callers `await`, inputs/outputs `Sendable`. Use for CPU-bound work only:
image/video processing, compression, parsing large payloads, ML inference
glue. Do not use for waiting (network/disk) — suspension already frees the
actor. Profile with Instruments first; measure main-thread stall before and
after. Mutable state inside a `@concurrent` function needs its own
synchronization or an actor — offloading does not make shared state safe:

```swift
nonisolated final class PhotoProcessor {
    // cache needs protection: use an actor or lock, or make extract
    // stateless and cache on the main-actor side
    @concurrent static func extractSubject(from data: Data) async -> Sticker { ... }
}
```

## Decision table
| Code | Isolation |
| --- | --- |
| View models, UI state, app logic | main actor (default) |
| Network/disk waiting | async on caller's actor |
| CPU-bound transform | `@concurrent`, Sendable in/out |
| Shared mutable subsystem state | dedicated actor |
| Pure functions | nonisolated, no annotation needed |
| Legacy DispatchQueue code that works | leave; migrate when touched |

## Anti-patterns
- `@concurrent` on every async function (recreates old complexity + hops).
- `nonisolated`/`@unchecked Sendable` to silence diagnostics.
- Assuming async = background; under this model async stays put, so code
  that secretly relied on background execution now blocks UI — profile.
- Fighting the compiler: a data-race diagnostic describes a real race.
- Skipping availability checks for concurrency-adjacent framework APIs.

## Migration verification
Clean build with warnings as errors for concurrency diagnostics; thread
sanitizer run where supported; rapid navigation/cancellation tests;
background/foreground transitions; profile main thread on oldest supported
device; no new unchecked annotations without written justification.

## Worked before/after

Globals:
```swift
// Before: non-Sendable shared mutable state — error under strict checking
final class StickerLibrary { static let shared = StickerLibrary() }
// After: main-actor isolation (explicit or via default isolation)
@MainActor final class StickerLibrary { static let shared = StickerLibrary() }
```

Default-isolation mode: with main-actor default inference enabled for an app
target, the annotations above become implicit — types, statics, and protocol
conformances are main-actor isolated unless marked `nonisolated`. Recommended
for apps/scripts/executables; opt-in per target; libraries adopt deliberately.

Offloading with state:
```swift
nonisolated final class PhotoProcessor {
    private var cache: [String: Sticker] = [:]   // NOT safe as-is
    func extract(data: Data, id: String) async -> Sticker {
        if let hit = cache[id] { return hit }
        let made = await Self.extractSubject(from: data)  // @concurrent
        cache[id] = made    // race if extract() runs concurrently
        return made
    }
    @concurrent static func extractSubject(from data: Data) async -> Sticker { ... }
}
```
Fixes: make the processor an actor, guard the cache with a lock, or keep the
cache on the main actor and offload only the stateless transform. The
approachable-concurrency settings make the *caller's* state safe; they do
not synchronize state inside nonisolated types. This distinction is the most
common migration misunderstanding.

## Profiling protocol
1. Signpost the suspected hot path; record on oldest supported device.
2. Confirm main-thread stall duration and frequency.
3. Offload only the CPU-bound segment; re-measure end-to-end latency
   (hop overhead can exceed savings for small payloads).
4. Check memory: concurrent transforms of large data multiply peak usage.
