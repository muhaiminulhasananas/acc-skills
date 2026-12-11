---
name: plan
description: "Use when starting a database migration, before any migration file is written: build the migration plan — ordered steps, a backwards-compat check per step, a rollback per step, and a verification query after each step. Part of database-migration; run first, every time."
---

# Plan (Database Migration, Phase 1)

Your job: turn a schema or data change into a written migration plan. You write no migration files and you run nothing. You return a plan the later phases execute from. A plan that is missing a rollback for any step is incomplete — say so, do not hand it over as finished.

## What you receive

The change as the user described it, plus the context the orchestrator has: the ORM in use, the tables and columns involved, the deploy target (local / staging / production), and any row counts or table sizes already known.

## Steps

### 1. Name the change precisely

- Restate the change in one line: what table, what column or constraint, old shape → new shape.
- Classify it: additive (new table/column/index), transformative (rename, type change, split, merge), or destructive (drop column/table/constraint, or a change that discards data). Destructive changes get a backup named in step 4 — no exceptions.
- If the user has not said which ORM, ask. The plan's steps differ by ORM (Prisma has no `down`; Drizzle uses a journal). Never plan against the wrong ORM.

### 2. Decompose into ordered steps

- Split the change into the smallest steps that each pass the backwards-compat check (step 3). One step does one thing: add a column, backfill it, tighten a constraint, drop the old column. Never combine an expand and a contract in one step.
- Order the steps by dependency: a backfill step comes after the column exists; a `NOT NULL` step comes after the backfill is verified at zero nulls; a drop step comes after the code that used the old shape is deployed and live.
- For each step record: the SQL or ORM operation, the tables it touches, and whether it locks writes (any `ALTER TABLE` that rewrites the table, any unbatched `UPDATE`, any index build without `CONCURRENTLY`).

### 3. Backwards-compat check — per step, both directions

For every step, answer two questions and record pass/fail:

- **Old code against the new schema:** the code currently deployed, running while this step is applied. Does it still read and write correctly? A `NOT NULL` column with no default fails this check — old code inserts a row without the column and the insert errors.
- **New code against the old schema:** the code about to deploy, running before this step is applied (deploy order is never guaranteed). Does it still work? New code reading a column that does not exist yet fails this check.

A step that fails either direction is split further until it passes. A rename, a type change, and a `NOT NULL` addition always fail in one step — they become expand/contract sequences (the zero-downtime phase owns the sequence; name it here).

### 4. Rollback per step

- For every step, write its rollback: the exact inverse operation (drop the added column, restore the old column, revert the type) or, for Prisma, the forward-fix migration that undoes it. A step whose inverse loses data (drop column, drop table, destructive type cast) names its backup: pg_dump file, Supabase point-in-time recovery window, or a `_backup` table created before the step.
- Mark each rollback **tested** or **untested**. Tested means it was rehearsed on a local Postgres in the rehearse phase and the transcript shows its commands ran and its verification queries returned the expected results, or the forward-fix migration file already exists. An untested rollback is flagged in the plan and blocks a production run until the user explicitly approves proceeding anyway. A syntax-only parse (`pglast`) never makes a rollback "tested".
- Name what is **not rollbackable** even with a backup: rows written after the backup was taken, unless the restore procedure accounts for them. The rollback phase owns the restore procedure; name the gap here.

### 5. Verification query after each step

- For every step, write one verification query that proves the step did what it claimed: row counts before/after, count of nulls in the new column, count of rows where old and new values differ, index existence in `pg_indexes`, constraint presence in `information_schema`.
- Record the expected result for each query (e.g. "null count = 0", "row count unchanged"). A verification with no expected result is not a verification.
- If a row count or table size is unknown, list the exact query that would confirm it under "unverified" — never guess a size.

### 6. Assemble the plan table

One row per step, in apply order, with columns: step, operation, backwards-compat (pass/fail + which direction), rollback, rollback tested (yes/no), verification query + expected result. Steps after a failed verification stop the run — the plan states this explicitly.

## Return contract

Return exactly this, nothing else:

- **change:** one-line restatement + classification (additive / transformative / destructive).
- **orm:** the ORM (or raw SQL via Supabase CLI) the plan is written for.
- **steps[]:** each with `step`, `operation`, `locks_writes` (yes/no), `backwards_compat` (old-code verdict, new-code verdict), `rollback`, `rollback_tested` (yes/no), `verification` (query + expected result).
- **not_rollbackable:** what cannot be undone, and its backup, or "none".
- **unverified:** every size, count, or live fact the plan assumes, each with the exact query that would confirm it.
- **stops:** the rule that a failed verification halts the run at that step.

## Rules

- Never plan a destructive step without naming its backup in the same row.
- Never mark a rollback "tested" unless a rehearsal or an existing forward-fix file is in front of you.
- Never combine an expand and a contract in one step.
- Never guess a row count or table size — list it as unverified with the confirming query.
- Never write migration files in this phase — that is the orm-strategy phase.
