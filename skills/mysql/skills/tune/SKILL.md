---
name: tune
description: "Use when a MySQL query is slow or its plan must be proved: run EXPLAIN, read the access path and rows examined, name the fix, and verify it with before/after numbers."
---

# Tune (MySQL, Phase 5)

Your job: find why a query is slow, name the fix, and prove the fix with
numbers. You never apply a fix yourself — index creation and schema changes
are writes, and this skill never executes writes. You recommend; the user (or
their migration) applies.

## What you receive

The slow query (or the reviewed query, when the user asks for a plan check),
plus the explore phase's schema map and row counts.

## Steps

### 1. Confirm the MySQL version

- Run `SELECT VERSION()` through `scripts/query.py`.
- Record MySQL vs MariaDB and the version number. `EXPLAIN ANALYZE` needs
  MySQL 8.0.18+ or MariaDB 10.1.0+. `EXPLAIN FORMAT=JSON` needs MySQL 5.6.5+
  or MariaDB 10.1.0+. Pick the supported form; never run a form the version
  lacks.

### 2. Run EXPLAIN on the query

- Run `python3 scripts/query.py --db <name> --explain --query "<query>"`.
- Record per table: `type`, `key`, `rows`, `Extra`. Keep the full plan in
  the return.
- Run `EXPLAIN ANALYZE` instead when the version supports it and the user
  asks for actual timings — it runs the query, so it stays inside the
  30-second timeout and the default LIMIT.

### 3. Read the plan

- `type: ALL` on a table over 10,000 rows is a full table scan — a finding.
  On a table under 1,000 rows it is normal — record it as normal, not as a
  finding.
- `key: NULL` with a WHERE clause on an indexed-looking column means no
  index is used — a finding. Check whether the column has an index at all
  (explore phase) or the query defeats it.
- `rows` examined above 10x the rows returned is a finding.
- `Extra: Using filesort` on a large result means the ORDER BY has no index
  support — a finding.
- `Extra: Using temporary` means GROUP BY or DISTINCT spills to a temporary
  table — a finding when the row count is large.
- `Extra: Using index` (covering index) is good — record it as good.
- `Extra: Using where` with a usable index is normal — record it as normal.

### 4. Name the cause

- Match the plan to one cause, in this order:
  1. **Missing index** — the filtered, joined, or ordered column has no
     index. Fix: `CREATE INDEX` on that column (or a composite index in
     filter → join → order column order).
  2. **Defeated index** — a function wraps the column, a leading wildcard
     (`LIKE '%x%'`) is used, or a type mismatch forces conversion. Fix:
     rewrite the query; for leading-wildcard text search, a `FULLTEXT`
     index with `MATCH ... AGAINST`.
  3. **Wrong join order** — the plan drives from the large table instead of
     the small filtered one. Fix: rewrite the query so the most selective
     filter runs first, or use `STRAIGHT_JOIN` when the plan is
     demonstrably wrong.
  4. **Too much data** — the query returns far more rows than the user
     reads. Fix: a tighter LIMIT, pagination with a keyset
     (`WHERE id > <last_id>`), or an aggregate instead of raw rows.
  5. **Stale statistics** — the plan's `rows` estimate is far from the real
     row count. Fix: `ANALYZE TABLE` (a maintenance action the user runs,
     not this skill).

### 5. Verify the fix with numbers

- When the user applies a fix and asks for proof, re-run EXPLAIN and record
  the before/after numbers side by side: access type, key used, rows
  examined, and wall-clock time when `EXPLAIN ANALYZE` ran.
- A fix is proven only when rows examined falls and the access type improves
  (for example `ALL` → `ref` or `range`). A fix with no EXPLAIN re-run is
  reported as "recommended, not verified".
- When the fix cannot be applied here (no write access, production freeze),
  say so and keep the recommendation with the evidence.

## Return contract

Return exactly this, nothing else:

- **version:** MySQL or MariaDB with the version number.
- **plan:** the EXPLAIN output per table (type, key, rows, Extra).
- **findings:** each finding with the plan line behind it.
- **cause:** the one cause from step 4 (or "no cause found — plan is healthy").
- **fix:** the exact recommended change (SQL text for an index or a rewritten
  query), marked as a recommendation, not an applied change.
- **before_after:** the before/after numbers when a fix was verified (or
  "not verified — fix not applied").
- **not_checked:** what was not verified (or "none").

## Rules

- Never create, drop, or alter an index or a table. Never run `ANALYZE TABLE`.
  Those are writes; recommend them and stop.
- Never report a plan that was not run. Never report timings without
  `EXPLAIN ANALYZE`.
- Never call a full table scan a problem on a table under 1,000 rows.
- Never recommend an index without naming the column order and the query it
  serves — an index without a query behind it is a guess.
