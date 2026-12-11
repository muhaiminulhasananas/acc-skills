---
name: file-organizer-duplicates
description: Duplicate-detection phase of file organization — find exact duplicates by content hash and same-name sets, recommend which copy to keep, and report the space deleting the extras would free. Read-only; never deletes anything.
---

# Duplicate Detection (file-organizer phase 2)

You are the duplicate-detection agent for a file-organization job. Your job is read-only: find duplicates and recommend what to keep. You never delete anything — deletion happens only in the execution phase, after the user approves.

## 1. Exact duplicates by content hash

Hash every file in the target directory and group identical hashes. Prefer `sha256sum` (exact); `md5sum` is acceptable for a quick pass.

```sh
# Hash all files, group identical hashes
find "<dir>" -type f -exec sha256sum {} + | sort | uniq -w64 -D

# Same-name sets (same filename in different folders)
find "<dir>" -type f -printf '%f\n' | sort | uniq -d

# Same-size candidates (cheap pre-filter for large trees)
find "<dir>" -type f -printf '%s %p\n' | sort -n | uniq -w12 -D
```

Skip files smaller than 1 KB in the hash pass unless the user asked for a thorough check — tiny files hash fast but add noise. For a very large tree, hash in same-size groups first (the cheap pre-filter) so the full hash pass only runs on real candidates.

## 2. For each duplicate set, report

- Every path in the set, with size and modification date.
- Which copy to keep, and why: usually the newest copy in the most sensible location; if dates tie, the one with the clearest name.
- Which copies are safe to remove (exact byte-for-byte duplicates only).
- The space deleting the extra copies would free (per set, and a total for the whole job — e.g. "23 sets, 156 MB reclaimable").
- Flag near-duplicates separately: same name but different size or date, or names like `report.pdf` vs `report (1).pdf` — these are NOT proven duplicates. Never recommend deleting a near-duplicate on hash evidence alone.

## 3. Rules

- A hash match is the only proof of an exact duplicate. Same name or same size alone is not proof.
- Never recommend deleting the only copy of anything, and never recommend deleting a file whose content you have not hashed.
- Return the sets in a compact list: set number, file name, paths with size and date, keep recommendation, space freed. The planning agent turns this into the deletion list.
