# Store Design Details (swift-actor-persistence reference)

## Reference implementation shape (generic)
```swift
actor LocalRepository<T: Codable & Identifiable & Sendable> where T.ID == String {
    private var cache: [String: T] = [:]
    private let fileURL: URL

    init(directory: URL = .documentsDirectory, filename: String = "data.json") throws {
        fileURL = directory.appendingPathComponent(filename)
        cache = try Self.load(from: fileURL)   // sync; isolation not yet active
    }
    func save(_ item: T) throws { cache[item.id] = item; try persist() }
    func delete(id: String) throws { cache[id] = nil; try persist() }
    func find(id: String) -> T? { cache[id] }
    func loadAll() -> [T] { Array(cache.values) }
    private func persist() throws {
        let data = try JSONEncoder().encode(Envelope(version: 2, items: Array(cache.values)))
        try data.write(to: fileURL, options: .atomic)
    }
}
```
Dictionary keyed by ID gives O(1) lookup; generic over `Codable &
Identifiable` reuses across model types; atomic write prevents partial
files. Validate any configurable filename/directory (no path traversal from
untrusted input).

## Load and corruption policy
| Situation | Behavior |
| --- | --- |
| File missing | start empty (first launch) |
| File empty (0 bytes) | treat as corrupt unless your writer can produce it |
| Decode fails | quarantine (rename `data.corrupt-<timestamp>.json`), throw/report, start empty only after quarantine |
| Version older | migrate, then persist migrated form; keep backup until success |
| Version newer | refuse to load/overwrite; surface "update the app" state |
Never `try?` decode into emptiness: the next save overwrites recoverable data.

## Envelope and migrations
`{"version": N, "items": [...]}` from v1. Migration functions per step
(v1→v2, v2→v3), tested with fixture files captured from real old formats.
Additive optional fields usually decode without migration; renames/type
changes do not. Keep `Codable` models tolerant: default values for new
fields via custom decoding where needed.

## Reentrancy catalogue
- Read-check-await-write (claim/allocate patterns): mutate before await or
  re-check after.
- Iterating cache while awaiting inside the loop: snapshot first.
- Calling back into the same actor from a closure it invoked: deadlock is
  avoided by reentrancy, but state assumptions break the same way.
- `nonisolated` accessors for immutable config (file URL) are fine;
  `nonisolated` reaching mutable cache defeats the design.

## Write policy options
| Policy | Use for | Risk |
| --- | --- | --- |
| Persist every mutation | user-created content, settings changes | I/O cost at chatty rates |
| Debounced flush (dirty flag + timer/lifecycle) | sliders, drafts, telemetry | crash loses tail |
| Append-only log + compaction | event-like data, audit | complexity, replay cost |
Measure file size growth: whole-file JSON rewrite at 10k records is a
different product than at 100. Set a documented ceiling and a migration
path to SQLite/SwiftData/Core Data behind the same actor API.

## Concurrency testing
Hammer test: many tasks upserting/deleting distinct and shared IDs
concurrently; assert final cache and on-disk file agree, no lost updates
for distinct IDs, file always decodable. Kill-and-relaunch simulation:
persist, create a fresh store on the same directory, compare. Corruption
test: write garbage, expect quarantine + reported error, original bytes
preserved in quarantine file.

## UI integration
`@Observable @MainActor` view model mirrors actor state: `load()` pulls
`loadAll()`, mutations go through the actor then refresh the mirror.
Previews inject a store on a temp directory or an in-memory fake conforming
to the same protocol seam.

## When not to use this pattern
Large datasets, relational queries, partial updates, multi-process access
(app + extension sharing via app groups needs coordination beyond one actor),
or sync/conflict resolution — use a real database and keep the actor as a
facade if the API shape still fits.
