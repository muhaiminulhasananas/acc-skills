# MySQL / MariaDB Patterns — Deep Reference

Concrete DDL, query shapes, configuration starting points, and review
output format behind the main skill. All examples are illustrative;
verify against your engine version first.

## 1. Activation and version check

Use for: designing tables/indexes/constraints; reviewing migrations
before they run on large production tables; debugging slow queries,
lock waits, deadlocks, connection exhaustion; adding keyset pagination,
upserts, full-text search, JSON columns, or queues; configuring pools,
read replicas, TLS, slow logs.

First commands, always:

```sql
SELECT VERSION();
SHOW VARIABLES LIKE 'version_comment';  -- MySQL vs MariaDB vs fork
```

Divergences that bite: MySQL treats row aliases as the replacement for
`VALUES(col)` in `ON DUPLICATE KEY UPDATE` and deprecates `VALUES()`;
MariaDB documents `VALUES(col)` as the supported form — so `VALUES()`
is the cross-engine-compatible choice, row aliases only after
confirming MySQL. `SKIP LOCKED` is queue-only (below). Replication
terminology differs by version (section 8).

## 2. Schema defaults with worked DDL

```sql
CREATE TABLE orders (
  id         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  account_id BIGINT UNSIGNED NOT NULL,
  status     VARCHAR(32) NOT NULL,
  total      DECIMAL(15,2) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
             ON UPDATE CURRENT_TIMESTAMP,
  deleted_at DATETIME NULL,
  PRIMARY KEY (id),
  KEY idx_orders_account_status_created (account_id, status, created_at),
  KEY idx_orders_active (account_id, deleted_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

Decision table: surrogate PKs → `BIGINT UNSIGNED AUTO_INCREMENT` (not
`INT` on tables that can pass 2B rows); UUID lookup keys → `BINARY(16)`
with conversion helpers (not `VARCHAR(36)` PKs on hot tables — random
UUIDs also fragment the clustered index); money/exact quantities →
`DECIMAL(p,s)` (never FLOAT/DOUBLE); user text → `utf8mb4` (not legacy
`utf8`/`utf8mb3`, which cannot store 4-byte characters); timestamps →
`DATETIME` with UTC managed by the app, knowing it stores no zone
metadata (vs `TIMESTAMP`, which converts); soft deletes →
`deleted_at DATETIME NULL` plus scoped indexes, never unindexed
filtering; extensible status → lookup table or constrained `VARCHAR`,
not `ENUM` when values change often (ENUM changes are DDL).

## 3. Indexing procedure

Composite order: equality predicates first, then range/sort columns.
The index above serves `WHERE account_id=? AND status='pending' AND
created_at>=? ORDER BY created_at DESC LIMIT 50` without a sort step.
Before adding/changing any index, `EXPLAIN` the real query with real
parameters and read: `type=ALL` on a large table (full scan), `key=NULL`
despite a selective predicate, very high `rows` estimate on an
interactive path, `Extra` showing `Using temporary`, `Using filesort`,
or broad `Using where`. Each index taxes writes, migration time, backup
size, and buffer pool — justify it with a query, drop unused ones.
Watch for index-defeating predicates: functions on columns
(`DATE(created_at)=…` → use a range), implicit type conversion
(string vs int), leading-wildcard `LIKE`.

## 4. Query patterns in full

**Upsert, cross-engine:**
```sql
INSERT INTO user_settings (user_id, setting_key, setting_value)
VALUES (?, ?, ?)
ON DUPLICATE KEY UPDATE setting_value = VALUES(setting_value),
                        updated_at = CURRENT_TIMESTAMP;
```
**Upsert, MySQL row-alias (8.0.19+):** same statement with
`VALUES (?, ?, ?) AS new` and `setting_value = new.setting_value`.
Ensure the unique key that triggers the update is the one you mean;
with multiple unique keys the behaviour is ambiguous.

**Keyset pagination:** `WHERE (created_at, id) < (?, ?) ORDER BY
created_at DESC, id DESC LIMIT 50`, backed by `INDEX (created_at, id)`.
The tiebreaker `id` must appear in predicate, sort, and index. Deep
`OFFSET` scans and discards rows; keyset is O(page) at any depth.

**JSON:** extension data only, not fields needing relational filtering
or constraints. For a frequently queried path, expose a generated
column and index it:
```sql
event_type VARCHAR(64) GENERATED ALWAYS AS
  (JSON_UNQUOTE(JSON_EXTRACT(payload, '$.type'))) STORED,
KEY idx_events_type (event_type)
```
Keep foreign keys, ownership, tenancy, lifecycle fields relational.

**Full-text:** `ALTER TABLE articles ADD FULLTEXT KEY
ft_articles_title_body (title, body);` then `MATCH(title, body)
AGAINST (? IN NATURAL LANGUAGE MODE)` for both score and filter,
ordered by score. Move to external search when you need typo
tolerance, complex ranking, cross-table facets, or language-specific
analysis beyond built-in behaviour (min token size, stopwords).

## 5. Transactions, deadlocks, queues

Lock in deterministic order; do external calls before opening the
transaction:
```sql
START TRANSACTION;
SELECT id, balance FROM accounts WHERE id IN (?, ?) ORDER BY id FOR UPDATE;
UPDATE accounts SET balance = balance - ? WHERE id = ?;
UPDATE accounts SET balance = balance + ? WHERE id = ?;
COMMIT;
```
Deadlock/lock-wait checklist: deterministic lock order across all code
paths; no external API calls inside transactions; indexes on predicates
used by UPDATE/DELETE/locking reads (else gap/next-key locks cover far
more rows than intended); on deadlock roll back and retry the whole
transaction with a bounded, jittered budget — never retry just the
failed statement; capture `SHOW ENGINE INNODB STATUS\G` promptly, it is
overwritten by later events. Know your isolation level (default
REPEATABLE READ) and its locking consequences.

Queue claim:
```sql
START TRANSACTION;
SELECT id FROM jobs WHERE status='pending'
ORDER BY created_at LIMIT 1 FOR UPDATE SKIP LOCKED;
UPDATE jobs SET status='processing', started_at=CURRENT_TIMESTAMP
WHERE id = ?;
COMMIT;
```
`SKIP LOCKED` skips locked rows and can return an inconsistent view —
acceptable for queue-like work, forbidden for accounting or
integrity-sensitive reads. Pair with visibility timeout/retry design
for crashed workers.

## 6. Connection pools, sized from the database outward

SQLAlchemy shape: `pool_size=10, max_overflow=5, pool_timeout=30,
pool_recycle=240, pool_pre_ping=True, connect_timeout=5`. Node mysql2
shape: `waitForConnections:true, connectionLimit:10, queueLimit:0,
enableKeepAlive:true, keepAliveInitialDelay:30000`, parameterized
`pool.execute('… WHERE account_id = ? LIMIT 50', [accountId])`.
Invariant: pool recycle/max-lifetime below server `wait_timeout`
(e.g. recycle 240s against `wait_timeout=300`); `pool_pre_ping` /
validate-on-borrow recovers from network and failover events. Total
connections across all app instances must stay well under
`max_connections` with headroom for admin and replication. Exhaustion
usually means leaked or long-held connections or slow queries, not a
too-small pool.

## 7. Diagnostics

First pass: `SHOW FULL PROCESSLIST;`, `SHOW ENGINE INNODB STATUS\G;`,
`SHOW VARIABLES LIKE 'slow_query_log';`, `… LIKE 'long_query_time';`.
Enable slow log in a controlled way: `SET GLOBAL slow_query_log='ON';
SET GLOBAL long_query_time=1; SET GLOBAL
log_queries_not_using_indexes='ON';` Review top offenders by total
time, not count. `EXPLAIN ANALYZE` only when safe to execute — it runs
the statement and can be expensive on production-sized data. Also check
buffer-pool hit rate and redo/undo pressure before blaming "the
database" generally; lock waits via performance_schema data-lock views.

## 8. Replication

Replicas lag. Never route read-your-own-write paths, checkout flows,
permission checks, or idempotency-key reads to a replica immediately
after a write; pin to primary or wait for a GTID/position. Status
commands: legacy `SHOW SLAVE STATUS\G`, newer `SHOW REPLICA STATUS\G`
where supported — check version before standardizing. Monitor SQL
thread health, IO thread health, and lag with alerting; a replica
silently hours behind is worse than one that is down. Keep binlog
format `ROW`; test failover and backup restore — an untested backup is
a hope.

## 9. Security and configuration starting point

```sql
CREATE USER 'app'@'%' IDENTIFIED BY '<from secret manager>';
GRANT SELECT, INSERT, UPDATE, DELETE ON appdb.* TO 'app'@'%';
ALTER USER 'app'@'%' REQUIRE SSL;
SELECT user, host FROM mysql.user WHERE user = '';
DROP USER IF EXISTS ''@'localhost';
DROP USER IF EXISTS ''@'%';
```
No `ALL PRIVILEGES` or `*.*` for app users; TLS when traffic crosses
hosts; credentials in the secret manager, never in examples/scripts/
repos; migration/admin users separate from runtime users; audit bind
address and public exposure before tuning performance. Never edit
`mysql.user` directly — use CREATE/ALTER/DROP USER.

Dedicated-host config prompt for review (not a preset):
`innodb_buffer_pool_size=4G`, `innodb_flush_log_at_trx_commit=1`,
`sync_binlog=1` (full durability — relaxing trades safety for speed,
decide consciously), `max_connections=300`, `thread_cache_size=50`,
`wait_timeout=interactive_timeout=300`, `innodb_lock_wait_timeout=10`,
slow log on with `long_query_time=1` and log-queries-not-using-indexes,
`log_bin=mysql-bin`, `binlog_format=ROW`,
`binlog_expire_logs_seconds=604800` (7 days). Size memory, connections,
retention, and durability from workload, hardware, backup policy, and
recovery objectives; change one variable at a time and observe.

## 10. Anti-patterns and review output

Anti-patterns: `SELECT *` in hot paths (over-fetch, brittle clients →
explicit columns); deep OFFSET (→ keyset); no index on FK joins (slow
joins, lock-heavy deletes → index FK columns intentionally); long
transactions (lock waits, undo growth → commit small units); direct DML
on `mysql.user`; admin-grant app user; pool recycle above
`wait_timeout`; replica reads after writes.

When reviewing, return: (1) engine/version assumptions; (2)
highest-risk correctness, lock, security, migration issues; (3) exact
SQL/code for the safe path; (4) validation plan — EXPLAIN, migration
dry run on restored production-like volume (online DDL
`ALGORITHM=INPLACE/INSTANT` or gh-ost/pt-osc where needed), lock/
deadlock check, rollback criteria; (5) MySQL/MariaDB syntax differences
affecting the recommendation. Related: postgres-patterns,
database-migrations, backend-patterns, security-review skills; a
database-reviewer agent for broader workflow.
