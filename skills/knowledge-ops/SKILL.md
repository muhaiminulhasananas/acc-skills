---
name: knowledge-ops
description: Organize, ingest, deduplicate, sync, and search knowledge across local files, memory stores, vector indexes, and git-backed notes. Use when saving or finding information across multiple knowledge systems without creating duplicates or losing provenance.
---

# Knowledge Operations

Knowledge systems fail by accumulation: five copies, none authoritative.
Every operation here answers: where is the source of truth, and how will this
be found again?

## Layer model (adapt names to the user's actual tools)
1. **Working context** — current session/task state; ephemeral.
2. **Quick memory** — short facts and preferences, fast recall.
3. **Structured store** — entities/relations (MCP memory, database) for
   queryable facts.
4. **Durable documents** — git repo or notes vault; human-readable, versioned.
5. **External systems** — tickets, docs, wikis owned by other tools; link,
   do not copy wholesale.
6. **Archive** — cold storage, rarely searched, never silently deleted.

## Ingestion workflow
1. **Classify**: fact, decision, procedure, reference, or raw capture; assign
   owner/source and date. Decisions record rationale and alternatives rejected.
2. **Deduplicate before writing**: search each target layer by title, key
   terms, and identifiers. If a near-duplicate exists, update/merge it and
   note supersession instead of adding a rival copy.
3. **Store once, link elsewhere**: full content in the authoritative layer;
   other layers hold a pointer + one-line summary.
4. **Index for retrieval**: title in the words a future searcher would use,
   tags from the existing vocabulary (do not invent near-synonym tags),
   provenance (source URL/person, captured date).
5. **Respect sensitivity**: secrets never enter knowledge stores; personal
   data minimized, access-controlled, and excluded from shared/synced layers
   unless explicitly intended.

## Sync operations
- Define direction per pair of systems (one-way mirror vs bidirectional) and
  conflict rule (newest wins is rarely right for decisions — flag conflicts
  for human review).
- Sync is idempotent: re-running produces no duplicates (stable ids or
  content hashes). Dry-run first, report creates/updates/conflicts, then apply.
- Deletions propagate only with explicit approval; default to tombstoning.

## Retrieval
Search across layers, rank by authority and recency, cite the source layer
and date in answers, and surface contradictions instead of silently picking
one. If nothing is found, say which layers were searched.

## Example
Decision "use Postgres for billing" → durable doc with rationale; quick-memory
one-liner linking to it; structured store entity `billing-db` updated;
old MySQL note marked superseded, not deleted.

## Pitfalls
- Copying the same note into three tools "for safety".
- Vector-indexing everything including secrets and stale drafts.
- Tag sprawl; titles like "Notes 12" that no search will find.

## Verification gate
Each ingested item has one authoritative home, provenance, and findable
title/tags; dedupe search recorded; sync dry-run reviewed before applying;
retrieval answers cite sources; no secrets stored.

## Reference

Detailed patterns, worked examples, and edge cases: [references/layers-and-sync.md](references/layers-and-sync.md).
