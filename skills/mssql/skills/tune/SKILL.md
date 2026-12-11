---
name: mssql-tune
description: "Phase 5 of the mssql skill — run a T-SQL query's execution plan with STATISTICS IO and TIME, find the slow operator, fix it, and prove the fix with before/after numbers. Use when a query is slow, the user asks why it is slow, or a plan shows a scan."
---

# Tune (MSSQL, Phase 5)

Find the slow part with the real plan, fix it, and prove the fix with
numbers. A tuning claim without a before/after plan is an opinion, not a
result.

## Inputs

- The slow query text and the database name.
- The explore phase return: row counts and indexes on the tables involved.
- The `@@VERSION` output from the connect phase (plan features differ by
  version and edition).

## Steps

1. Run the query with `SET STATISTICS IO, TIME ON` before it and `SET
   STATISTICS IO, TIME OFF` after it, and record elapsed time, CPU time,
   and logical reads per table.
2. Get the estimated plan with `SET SHOWPLAN_XML ON`, run the query, then
   `SET SHOWPLAN_XML OFF`; record the most expensive operator, the index
   used (seek, scan, or lookup), and the estimated rows per operator.
3. Compare estimated rows with actual rows: a 10x gap means stale
   statistics — note `UPDATE STATISTICS <table>` as the first fix.
4. Diagnose from the plan, in this order:
   - Clustered index scan or table scan on a table over 10,000 rows →
     missing or unusable index.
   - Key lookup returning most rows → the index lacks INCLUDE columns.
   - Sort or hash match spilling to tempdb → missing index on the sort or
     join key, or a bad cardinality estimate.
   - Implicit conversion warning (CONVERT_IMPLICIT on a column) → the
     parameter type does not match the column type.
   - Leading-wildcard LIKE (`'%phone%'`) → no seek is possible; a
     full-text index with CONTAINS is the fix.
5. Check the missing-index DMVs for a second opinion:
   `SELECT * FROM sys.dm_db_missing_index_details WHERE database_id =
   DB_ID()` — record any suggestion that matches the slow query's tables.
6. Propose the fix as text only: the CREATE INDEX statement (with INCLUDE
   columns where the plan shows lookups), the rewritten query, or the
   statistics update. Never apply the fix — index creation is a write and
   stays with the user or their DBA.
7. Re-run steps 1–2 on the rewritten query (or, when the fix is an index
   that does not exist yet, state the expected gain from the plan's
   missing-index impact number) and record before/after elapsed time,
   logical reads, and operator.

## Return contract

Return to the coordinator:

- `before:` elapsed time, CPU time, logical reads, top operator, index used.
- `diagnosis:` the slow operator and the evidence behind it.
- `fix:` the proposed CREATE INDEX or rewritten query, as text only.
- `after:` the same numbers as `before` for the rewritten query, or
  "not measured — fix not applied".
- `not_applied:` the statement that the fix was recommended, not applied.

## Rules

- Never create, alter, or drop an index — tuning proposes, the user applies.
- A scan on a table under 1,000 rows is normal; report it as normal, not
  as a finding.
- Never report a plan from memory — every operator and read count comes
  from an actual run in this phase.
- When the query runs on Azure SQL, note that Query Store
  (`sys.query_store_runtime_stats`) holds the history the on-premises plan
  cache does not keep.
