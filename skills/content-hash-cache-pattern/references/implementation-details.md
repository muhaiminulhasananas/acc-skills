# Implementation details

Use for expensive recurring file work (PDF/OCR/text/image), `--cache/
--no-cache` CLIs, wrapping pure functions unmodified. Skip always-fresh
data, entries so large streaming wins, parameter-dependent results
unless parameters join the key.

```python
import hashlib
from pathlib import Path
_HASH_CHUNK_SIZE = 65536  # 64 KiB, flat memory
def compute_file_hash(path: Path) -> str:
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while chunk := handle.read(_HASH_CHUNK_SIZE):
            digest.update(chunk)
    return digest.hexdigest()
```
Rename/move = hit, edit = new key, no index needed. Immutable entry,
one `{hash}.json` per entry (O(1) lookup):
```python
@dataclass(frozen=True, slots=True)
class CacheEntry:
    file_hash: str
    source_path: str  # provenance only, never key material
    document: ExtractedDocument
```
Lazy `mkdir(parents=True, exist_ok=True)`; UTF-8 JSON
`ensure_ascii=False`; manual serialisation (`dataclasses.asdict()` on
nested frozen types is a foot-gun). Corruption is a miss, never a crash:
read `{hash}.json`, `deserialize_entry(json.loads(...))`, except
`(JSONDecodeError, ValueError, KeyError)` return `None`.

Service wrapper keeps extractor pure; logs truncated hash:
```python
def extract_with_cache(file_path, *, cache_enabled=True, cache_dir=Path(".cache")):
    if not cache_enabled:
        return extract_text(file_path)
    file_hash = compute_file_hash(file_path)
    if (cached := read_cache(cache_dir, file_hash)) is not None:
        logger.info("Cache hit: %s (hash=%s)", file_path.name, file_hash[:12])
        return cached.document
    logger.info("Cache miss: %s (hash=%s)", file_path.name, file_hash[:12])
    doc = extract_text(file_path)
    write_cache(cache_dir, CacheEntry(file_hash, str(file_path), doc))
    return doc
```
Anti-patterns: path-keyed dict (breaks on move, stale on replace);
cache flags threaded into the processor (two responsibilities).

| Decision | Why |
|---|---|
| SHA-256 content key | path-independent, auto-invalidates |
| `{hash}.json` | O(1), no index to corrupt |
| Service wrapper | processor pure/testable |
| Manual serialisation | control of frozen/nested shapes |
| Corruption -> miss | graceful re-processing |
| Lazy mkdir; atomic rename | no setup; crash-safe entries |
| Params/version in key | logic change cannot serve stale output |

Verify: empty/one-chunk files; same content, two names (hit); stale
schema (miss, overwrite); concurrent misses (last rename wins, identical
output); wholesale cache deletion safe/documented.
