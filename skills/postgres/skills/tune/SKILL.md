---
name: postgres-tune
description: "Phase 4 of postgres — diagnose a slow query from its real EXPLAIN plan: name the cause, propose the index or rewrite, and say exactly how to confirm the fix. Use when the user asks why a query is slow or pastes an EXPLAIN or EXPLAIN ANALYZE plan."
---

# Tune (Postgres, Phase 4)

Diagnose from a real plan, never from a guess. No plan in front of you means
the cause is unconfirmed.

## Inputs

- The slow query and its `EXPLAIN` or `EXPLAIN ANALYZE` output (pasted by
  the user or produced by the Query phase with explicit approval).
- The Explore phase's map (table sizes, foreign keys, existing indexes).

## Steps

1. **Get a real plan before diagnosing.** If no plan is in front of you,
   return the exact statement that produces one:
   `EXPLAIN (ANALYZE, BUFFERS) <query>;` — and say the cause is
   unconfirmed until it runs. `EXPLAIN ANALYZE` executes the query, so it
   runs only with the user's explicit approval for that one statement, and
   never on a write.
2. **Read the plan top-down and name the expensive node.** Look for, in
   this order:
   - `Seq Scan` on a table with more than 10,000 rows — the usual cause.
   - `Rows Removed by Filter` close to the rows scanned — the filter has
     no index, or the wrong one.
   - `Buffers: shared read` far larger than `shared hit` — the working set
     does not fit in cache.
   - `Nested Loop` with a large inner side — the inner table needs an
     index on the join column.
   - `Sort` with `Sort Method: external merge Disk` — the sort spills; a
     larger `work_mem` for the session or an index that returns rows in
     order fixes it.
   - `Hash Join` with `Buckets` spilling or a `Memoize` miss — the hash
     does not fit in `work_mem`.
   Record the node, its actual time, and its actual rows for each finding.
   Quote the plan line — never paraphrase a number.
3. **Propose the smallest fix first.** In this order:
   1. An index the query needs (composite on `(filter_col, sort_col)`,
      partial with `WHERE status = '...'` when the query always filters
      one status, covering with `INCLUDE (...)` when the query reads few
      columns). Every `CREATE INDEX` on a live table uses `CONCURRENTLY`.
   2. A rewrite (push the filter before the join, replace `SELECT *` with
      named columns, replace `OFFSET` pagination with keyset pagination on
      `(created_at, id)`).
   3. A session setting (`SET work_mem = '64MB'` for one session only —
      never a global change without the user's explicit approval).
   Never propose two fixes at once; the user applies one, re-runs the plan,
   and compares.
4. **Hand schema and index decisions to the right skill.** When the database
   is Supabase (or the fix touches RLS, a migration, or a foreign key),
   defer the index and migration wording to
   `supabase-postgres-best-practices` and say so — this skill diagnoses,
   that skill owns the schema change. Never re-decide its rules here.
5. **Confirm the fix with a second plan.** After the user applies the fix,
   re-run the same `EXPLAIN (ANALYZE, BUFFERS)` and compare: actual time,
   rows, and buffers before vs after. Report the comparison as a small
   table. If the second plan is not available, list the fix as unverified
   with the exact statement to confirm it.

## Return contract

Return to the coordinator:

- `cause:` the named cause, with the quoted plan line and its actual time
  and rows — or "unconfirmed, no plan seen" with the exact statement that
  would confirm it.
- `fix:` the single smallest fix, as exact SQL in a fenced `sql` block
  (index with `CONCURRENTLY`, rewrite, or session setting).
- `before_after:` the comparison table when a second plan exists; otherwise
  the fix is listed under `unverified`.
- `unverified:` every claim that needs a live check, each with the exact
  statement to run.
- `deferred:` any decision handed to `supabase-postgres-best-practices`,
  with the reason.

## Rules that never bend

- Never invent a measurement. A cause without a plan line is a hypothesis,
  labelled as one.
- Never propose an index on a live table without `CONCURRENTLY`.
- Never run `EXPLAIN ANALYZE` without the user's explicit approval for that
  one statement — it executes the query.
- One fix at a time. A list of five simultaneous changes cannot be measured.
