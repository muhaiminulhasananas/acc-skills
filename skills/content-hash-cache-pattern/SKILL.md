---
name: content-hash-cache-pattern
description: Cache expensive file-processing results keyed by SHA-256 content hash so renames and moves still hit, edits auto-invalidate, and processing code stays cache-free. Use for repeated PDF/image/text extraction or analysis pipelines.
---

# Content-Hash Cache Pattern

When processing a file is expensive (parsing, OCR, embedding, image analysis) and the same content recurs, key the cache by *what the file contains*, not where it lives. A SHA-256 of the bytes survives renames, moves, and copies, and any edit produces a new key — invalidation is automatic and exact.

## When it fits / doesn't

Fits: deterministic processing of file content; repeat runs over mostly-unchanged corpora; CLI tools where users re-run over the same folder.

Doesn't fit: results depend on external state (time, remote data, model version you don't control — though see versioning below); files are huge and hashing costs as much as processing; output must never be stale for compliance reasons. For cheap processing, skip caching entirely — complexity is a cost too.

## Design

### Key

```
key = sha256(file_bytes)  →  hex digest
```

Stream the file in chunks (64 KiB–1 MiB) so memory stays flat on large inputs. Include processing parameters in the key material when they change output: hash `digest + canonical_json(params)` so `--lang=bn` and `--lang=en` don't collide.

### Entry

Store one file per entry (e.g. `<cache_dir>/<digest>.json`) containing the result plus metadata: created-at, processor version, source size. Write atomically — write to a temp file in the same directory, then rename — so a crashed run never leaves a half-written entry that later reads as valid.

### Service layer

Keep the processing function pure and cache-ignorant. A thin wrapper owns the cache:

```python
def process_cached(path, *, cache_dir, use_cache=True):
    digest = hash_file(path)
    entry = cache_dir / f"{digest}.json"
    if use_cache and entry.exists():
        return load(entry)               # hit: no processing
    result = process(path)               # pure function, testable alone
    if use_cache:
        store_atomically(entry, result)  # miss: populate
    return result
```

This separation means unit tests for `process` need no filesystem, and cache behavior can change without touching processing logic.

### Versioning

When processing logic changes, old entries are wrong-but-present. Bake a `PROCESSOR_VERSION` constant into the entry (or the key) and treat mismatched versions as misses. Bump it whenever output semantics change — forgetting this is the classic way this pattern serves stale results forever.

## Operational concerns

- **Eviction:** content-hash caches only grow. Cap by total size or age (LRU by access time), or document that the cache dir is safe to delete wholesale. Never let eviction delete entries mid-run that another process is reading — rename-then-delete or accept rare recomputation.
- **Concurrency:** two processes missing simultaneously will both compute and both write; atomic rename makes last-writer-wins harmless since content (and thus result) is identical.
- **Corruption:** if an entry fails to parse, treat as a miss and overwrite. Never crash a pipeline over a cache file.
- **Opt-out:** expose `--no-cache` (and ideally `--cache-dir`) on CLIs. Debugging with a cache you can't disable is misery.
- **Privacy:** cached results may contain extracted text from sensitive documents. Put the cache somewhere with the same sensitivity as the source, and say so in docs.

## Example

A tool extracts text from 500 PDFs nightly; typically 5 change. Path-keyed caching breaks when the folder is reorganized and serves stale text when a PDF is replaced in place. Content-keyed: 495 hits, 5 extractions, renames irrelevant, replacements detected by definition.

## Anti-patterns

- Keying by path + mtime: mtime changes on copy/touch without content change (false misses) and can stay equal after a same-second edit (false hits).
- Hashing only the first N bytes: collisions between files sharing a header (common with generated PDFs) return wrong results silently.
- Caching inside the processing function: couples logic to storage, makes both harder to test.
- No version stamp: the first logic change poisons every existing entry.
- Caching non-deterministic output (LLM calls without fixed seed/params) and presenting it as fresh.

## Verification gate

- [ ] Same content, different path → hit. Edited content, same path → miss.
- [ ] Parameter change → different entry; version bump → old entries ignored.
- [ ] Kill mid-write → no corrupt entry is ever read as valid.
- [ ] `--no-cache` truly bypasses both read and write.
- [ ] Cache dir deletion is safe and documented.

## Reference files

- `references/implementation-details.md` — chunked hashing, entry/storage code, service wrapper, decision table, edge-case verification.
