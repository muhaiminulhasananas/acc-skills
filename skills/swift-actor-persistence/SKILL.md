---
name: swift-actor-persistence
description: Build thread-safe local persistence in Swift with actors — an in-memory cache backed by atomic file storage, versioned formats, corruption recovery, and reentrancy-safe writes. Use when persisting app data concurrently, replacing lock or queue based storage, or designing offline-first local state.
---

# Swift Actor Persistence

An actor serializes access to its mutable state, which makes it a natural
home for a local store: no locks, no dispatch queues, and data races become
compile-time errors instead of heisenbugs. The design work is in what the
actor cannot do for you — durability, format evolution, and reentrancy.

## Core shape

```swift
actor ReadingListStore {
    private var items: [UUID: Book] = [:]
    private let fileURL: URL
    private var dirty = false

    init(directory: URL) throws {
        fileURL = directory.appendingPathComponent("reading-list.json")
        items = try Self.load(from: fileURL)   // synchronous; isolation not yet active
    }

    func book(id: UUID) -> Book? { items[id] }
    func all() -> [Book] { items.values.sorted { $0.addedAt < $1.addedAt } }

    func upsert(_ book: Book) throws {
        items[book.id] = book
        try persist()
    }

    func remove(id: UUID) throws {
        items[id] = nil
        try persist()
    }

    private func persist() throws {
        let data = try JSONEncoder().encode(Array(items.values))
        try data.write(to: fileURL, options: .atomic)
    }
}
```

Reads are dictionary lookups; writes update memory and file together so the
two never diverge silently. `.atomic` writes via a temp file and rename, so
a crash mid-write leaves the old file intact rather than a truncated one.

## Decisions that matter

**Load synchronously in `init`, fail visibly.** Async initializers complicate
every call site. But a decode failure must not silently become an empty
store that the next write then persists over the user's data. Distinguish
"file does not exist yet" (start empty) from "file exists but is corrupt"
(quarantine it — rename with a timestamp — surface the error, then start
empty). Silent data loss is the worst failure mode a store can have.

**Version the format from day one.** Wrap payloads in an envelope
(`{"version": 2, "items": [...]}`) so future migrations decode by version
instead of guessing. Write a migration test with a fixture file in the old
format for every version bump; storage bugs are discovered by users' data,
not by fresh installs.

**Mind reentrancy.** Actor isolation is released at every `await`. If a
method reads state, awaits something, then writes based on the stale read,
another call may have changed state in between:

```swift
// Hazard: two concurrent calls can both pass the check
func claim(id: UUID) async throws {
    guard items[id]?.claimedBy == nil else { return }
    await notifyServer(id)              // isolation released here
    items[id]?.claimedBy = currentUser  // may overwrite another claim
}
```

Fix by completing the state mutation before awaiting, re-checking after the
await, or splitting into a synchronous actor method plus outside work.

**Batch writes when mutations are chatty.** Persisting the whole file on
every keystroke-scale change wastes I/O. Mark dirty and flush on a debounce
or at lifecycle points (backgrounding, explicit save) — but then a crash
loses the unflushed tail, so choose per data type: settings can debounce,
user-created content should not.

**Keep the API domain-shaped.** Expose `upsert`, `remove`, `all` — not the
dictionary, not the file URL. Callers should not be able to bypass
persistence or depend on storage details. All types crossing the actor
boundary must be `Sendable`; value types (structs) make this effortless.

**Know when to outgrow JSON files.** Whole-file rewrite is fine for hundreds
to a few thousand small records. Beyond that — large datasets, queries,
partial updates, relationships — move to SQLite/SwiftData/Core Data behind
the same actor facade so call sites do not change.

## Combining with observable UI state

Keep the actor as the store and a `@MainActor @Observable` model as the
view-facing mirror: load from the actor into published state, send mutations
to the actor, then refresh the mirror from the actor's result. The view
never talks to the file, and the actor never knows about views.

## Pitfalls

- `nonisolated` escape hatches that quietly reintroduce races.
- Decoding with `try?` and treating corruption as emptiness.
- Awaiting inside a read-modify-write without re-checking state.
- Exposing the internal cache; external mutation skips persistence.
- Unversioned formats that make the first schema change a data-loss event.
- Testing only with fresh state; no fixture from the previous app version.

## Verification gate

- [ ] Corrupt-file path quarantines and reports; never silently overwrites
- [ ] Format is versioned; migration test uses an old-format fixture
- [ ] No await inside read-modify-write without a re-check
- [ ] Writes atomic; flush policy chosen per data type and documented
- [ ] Public API domain-shaped; boundary types `Sendable`
- [ ] Concurrent-access test hammers the store from many tasks without loss

## Reference

Detailed material: `references/store-design.md` — read it when implementing or reviewing in depth.
