---
name: swift-concurrency-6-2
description: Adopt Swift 6.2 approachable concurrency — main-actor-by-default code, async functions that stay on the caller's actor, isolated protocol conformances, and explicit @concurrent offloading for heavy work. Use when migrating a Swift project to 6.2, resolving data-race diagnostics, or deciding where code should run.
---

# Swift 6.2 Approachable Concurrency

Swift 6.2 reverses the old default. Instead of async code implicitly hopping
to background threads (and producing data-race errors in code that looked
safe), code stays on the caller's actor — typically the main actor for app
code — and parallelism becomes an explicit, deliberate choice. Most app code
is naturally single-threaded; the model finally admits it.

Verify the exact build settings and availability against your Xcode/Swift
version before applying snippets: approachable-concurrency features are
opt-in per target (main-actor default isolation and nonisolated-nonsending
behavior are separate switches), and library targets should adopt more
cautiously than app targets.

## The mental model

- **Default: main actor.** With default isolation enabled for an app target,
  types are main-actor isolated unless marked otherwise, globals are safe,
  and async functions resume on the actor they were called from.
- **Suspension is not parallelism.** `await` on a network call frees the main
  actor while waiting; it does not need a background thread. Only CPU-bound
  work (image processing, compression, heavy parsing) benefits from leaving.
- **Offloading is explicit.** Mark genuinely heavy, self-contained work
  `@concurrent` (on a `nonisolated` type/function) and `await` it from the
  main actor. Inputs and outputs crossing that boundary must be `Sendable`.

```swift
@MainActor
final class PhotoModel {
    private(set) var thumbnail: Image?

    func load(data: Data) async {
        // Stays on the main actor across the await; state access is safe.
        thumbnail = await Self.makeThumbnail(data)  // heavy part offloaded
    }

    @concurrent
    nonisolated static func makeThumbnail(_ data: Data) async -> Image {
        // CPU-bound decode/resize on the concurrent pool.
        Image(decoding: data).resized(to: 256)
    }
}
```

## Isolated conformances

A main-actor type can conform to a protocol with its isolation attached —
`extension Model: @MainActor Exportable` — and the compiler then only allows
that conformance to be used from the main actor. This replaces the old
workarounds (`nonisolated` methods reaching into isolated state, unchecked
`Sendable` claims) with a checked guarantee. If a nonisolated context needs
the conformance, that is a design signal: split the protocol or move the
requirement, do not silence the diagnostic.

## Migration workflow

1. **Inventory the current state:** Swift language mode per target, existing
   `@MainActor` annotations, `DispatchQueue` usage, `@unchecked Sendable`.
2. **Enable settings incrementally**, one target at a time, app targets
   first. Fix diagnostics by understanding them: each one marks a real
   isolation question, and the fix is usually "this belongs on the main
   actor" or "this value must be `Sendable`", rarely "add an annotation to
   make it quiet".
3. **Remove now-redundant annotations** where default isolation covers them;
   keep explicit isolation at module boundaries where it documents intent.
4. **Profile before offloading.** Use Instruments/signposts to find actual
   main-thread stalls; add `@concurrent` only there. Offloading everything
   reintroduces the complexity the model removed, plus context-switch cost.
5. **Test under stress:** thread sanitizer where applicable, rapid
   navigation/cancellation paths, and background/foreground transitions.

## Decision guide

| Situation | Choice |
| --- | --- |
| UI state, view models, app logic | Main actor (default) |
| Waiting on network/disk | `async` on the caller's actor |
| CPU-bound transform of `Sendable` data | `@concurrent` |
| Shared mutable state with its own lifecycle | A dedicated `actor` |
| Legacy queue-based code that works | Leave it; migrate when touched |

## Pitfalls

- Marking everything `@concurrent` "for performance" without profiling —
  most async code is waiting, not computing.
- `nonisolated` or `@unchecked Sendable` used to silence diagnostics whose
  underlying race is real.
- Assuming async means background: in this model it means the opposite, and
  code that secretly relied on background execution will now block the UI —
  find those spots by profiling, not by guessing.
- Enabling default isolation in a library target and changing its public
  contract for every consumer.
- Mutable global state outside any actor; protect it or eliminate it.

## Verification gate

- [ ] Build settings confirmed against the actual toolchain, per target
- [ ] Diagnostics fixed by isolation decisions, not suppression annotations
- [ ] `@concurrent` only on profiled CPU-bound work with `Sendable` boundaries
- [ ] Isolated conformances used instead of unchecked workarounds
- [ ] Cancellation, rapid navigation, and lifecycle transitions tested
- [ ] No new `@unchecked Sendable` without a written justification

## Reference

Detailed material: `references/migration-details.md` — read it when implementing or reviewing in depth.
