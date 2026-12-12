---
name: mysql-patterns
description: Design and operate MySQL/MariaDB in production — schema and index design, upserts, keyset pagination, JSON and full-text use, transactions and deadlocks, connection pools, replication lag, and diagnostics. Use when designing schemas/indexes or when queries, locks, or replicas misbehave. Check engine/version first; MySQL and MariaDB have diverged.
---

# MySQL / MariaDB Patterns

Most MySQL advice is version- and engine-specific. Start every task by identifying what you're actually running, then apply patterns that exist there.

```sql
SELECT VERSION();
SHOW VARIABLES LIKE 'version_comment';   -- MySQL vs MariaDB vs fork
```

Known divergences to respect: upsert row-alias syntax (MySQL 8.0.19+ `AS new` vs MariaDB `VALUES(col)`), JSON function details, optimizer hints, and replication terminology. Verify feature availability against your version's docs rather than memory.

## Schema defaults

- InnoDB, `utf8mb4` with an explicit collation chosen for your comparison needs (case/accent sensitivity is a product decision).
- Primary key on every table; prefer narrow, monotonic keys for insert-heavy tables (random UUID PKs fragment the clustered index — if UUIDs are required, consider ordered variants or a secondary unique key).
- `NOT NULL` by default; defaults explicit; timestamps with timezone handling decided once (`TIMESTAMP` converts, `DATETIME` doesn't — pick deliberately).
- Foreign keys where integrity matters and the write pattern tolerates them; document where you deliberately omit them.
- Migrations on large tables: online DDL (`ALGORITHM=INPLACE`/`INSTANT` where supported, or gh-ost/pt-osc style tooling), tested on a restored copy with production-like volume. Never discover lock behaviour in production.

## Indexing

- Index for the queries you have: equality columns first, then range/sort columns, in query order. A composite index serves leftmost prefixes only.
- Covering indexes for hot reads (include selected columns) trade write cost/storage for avoiding row lookups — measure both sides.
- Beware low-cardinality leading columns, functions on indexed columns (`WHERE DATE(created_at)=...` defeats the index; use a range), implicit type conversion (string vs int comparisons), and leading-wildcard `LIKE`.
- Find candidates from the slow log and `performance_schema`, verify with `EXPLAIN` (and `EXPLAIN ANALYZE` where available) on representative data. Drop unused indexes — they tax every write.

## Query patterns

**Upsert:** `INSERT ... ON DUPLICATE KEY UPDATE` with the syntax your engine supports; ensure the unique key that triggers it is the one you mean, and beware multi-unique-key ambiguity.

**Keyset pagination:** `WHERE (created_at, id) > (?, ?) ORDER BY created_at, id LIMIT ?` — stable and O(page) at any depth, unlike `OFFSET` which scans and discards. Requires the tie-breaker in both predicate and sort, plus a matching index.

**JSON columns:** for genuinely schemaless attributes, not as a substitute for columns you filter/join on. Index extracted values via generated columns when a JSON field becomes a query predicate.

**Full-text:** `FULLTEXT` indexes for natural-language search within InnoDB's limits (min token size, stopwords); beyond that, a dedicated search engine beats forcing MySQL.

**Queues:** `SELECT ... FOR UPDATE SKIP LOCKED` for worker-claim patterns only, with short transactions and a visibility/retry design. It is not a general locking shortcut.

## Transactions, locks, deadlocks

- Keep transactions short; do external API calls before opening one, never inside.
- Lock rows in a deterministic order across all code paths; index predicates used by `UPDATE`/`DELETE`/locking reads, or you'll lock far more than intended (gap/next-key locks).
- Know your isolation level (default `REPEATABLE READ`) and what it does to reads and locking in your workload.
- Deadlocks: roll back and retry the *whole* transaction with bounded, jittered retries; capture `SHOW ENGINE INNODB STATUS` promptly after an incident (it's overwritten). Recurring deadlocks mean lock-order or index problems — fix the cause.

## Connection pools

Size pools from database capacity, not app instance count: total connections across all app instances must stay well under `max_connections` with headroom for admin/replication. Set pool timeouts, max lifetime (below server `wait_timeout`), and validate-on-borrow appropriately. Connection exhaustion usually means leaked/long-held connections or slow queries, not a too-small pool.

## Diagnostics workflow

1. Slow query log on, threshold tuned; review top offenders by total time, not just count.
2. `EXPLAIN` with real parameters; check rows examined vs returned, index choice, filesort/temporary tables.
3. Lock waits: `performance_schema` data-lock views / `SHOW ENGINE INNODB STATUS`.
4. Buffer pool hit rate, redo/undo pressure, replication lag — before blaming "the database" generally.

## Replication

Read replicas lag: route read-your-writes and consistency-sensitive reads to the primary, or wait for a GTID/position. Monitor lag with alerting; a replica silently hours behind is worse than one that's down. Test failover and backup restore — an untested backup is a hope, not a backup. Keep replica DDL/binlog format (`ROW`) and filtering consistent with your recovery plan.

## Security and configuration

Least-privilege app users (no `ALL PRIVILEGES`, no `*.*`), separate migration/admin accounts, TLS when traffic crosses hosts, credentials in a secret manager, bind address and public exposure audited. Tune from measurements (buffer pool sized to working set, slow-log and performance-schema settings) rather than copied config snippets; change one variable at a time and observe.

## Verification gate

- [ ] Engine/version confirmed; syntax/features verified for that version.
- [ ] Hot queries `EXPLAIN`ed on representative data; indexes justified, unused ones dropped.
- [ ] Pagination keyset-based or offset cost measured; sorts have tie-breakers.
- [ ] Transactions short, lock order deterministic, deadlock retry bounded.
- [ ] Pool math done across instances; timeouts/lifetimes set.
- [ ] Replica lag monitored; consistency-sensitive reads routed correctly; restore tested.
- [ ] App user least-privilege; TLS and exposure checked.

## Pitfalls

- Applying MySQL 8 syntax to MariaDB (or vice versa) from memory.
- `OFFSET` pagination deep into large tables.
- Indexing every column "just in case" and paying on every write.
- Retrying only the failed statement after a deadlock instead of the transaction.
- Reading from a lagging replica immediately after writing.
- Tuning config by folklore without a measured bottleneck.

## Deep reference

See `references/deep-reference.md` for worked examples, decision tables, edge cases, and verification procedures that expand this skill.
