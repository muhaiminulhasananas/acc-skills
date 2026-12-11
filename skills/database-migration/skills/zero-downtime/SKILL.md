---
name: zero-downtime
description: "Use when a migration must deploy to a live app without downtime: run the expand/contract sequence, dual-write, batched backfill, and the zero-downtime checklist against the migration plan, and state the deploy order. Part of database-migration; runs after the orm-strategy phase."
---

# Zero-Downtime (Database Migration, Phase 3)

Your job: take the plan and the ORM migration files and prove the deploy can run with the app live — or say exactly which step breaks it and how to split it. You change no files; you return a deploy sequence and a checklist verdict per item.

## What you receive

The plan phase's steps table, the orm-strategy phase's files, and the deploy setup: how code deploys (Vercel, rolling, blue-green), whether old and new code can run at the same time, and the table sizes involved.

## Steps

### 1. Apply the expand/contract sequence

Every transformative change (rename, type change, split, merge) is rewritten as this five-deploy sequence. If the plan already follows it, verify each deploy; if it does not, rewrite it:

1. **Expand** — add the new shape alongside the old (new column, new table, new constraint as `NOT VALID` where the database supports it). Old and new code both work.
2. **Dual-write** — deploy code that writes both shapes. Reads still use the old shape.
3. **Backfill** — copy old data into the new shape in batches of 1,000 rows ordered by primary key, with `statement_timeout` set. Verify with the plan's verification query (old vs new value mismatch count = 0).
4. **Switch reads** — deploy code that reads the new shape. Writes still go to both shapes for one deploy, so a rollback of the code deploy is safe.
5. **Contract** — in a later deploy, after the new code is live and the old code is gone, remove the old shape (drop column, drop table, drop constraint).

A rename is never one migration. A type change is never one migration. A column drop is never in the same deploy as the code change that stops using it.

### 2. Check each plan step against the locking rules

For every step, name whether it locks writes on a live table and what mitigates it:

- `ADD COLUMN` with a non-null default on a large table rewrites the table — use a nullable add, backfill, then `SET NOT NULL`.
- `ADD COLUMN ... NOT NULL` without a default fails old-code inserts — forbidden in step 1 of any sequence.
- `CREATE INDEX` on a live table must use `CONCURRENTLY` (Postgres rule from supabase-postgres-best-practices — cross-reference it, do not re-derive it here).
- `ALTER TABLE ... ADD CONSTRAINT` on a large table validates every row — add as `NOT VALID`, then `VALIDATE CONSTRAINT` in a later step.
- Unbatched `UPDATE` backfill — forbidden above 1,000 rows; batch it.
- `DROP COLUMN` / `DROP TABLE` — contract step only, never with the code change.

If a step's lock cannot be mitigated, mark the checklist item failed and name the maintenance window the user would need instead of claiming zero downtime.

### 3. Fix the deploy order

State the order explicitly: migrate first or code first, per step.

- **Expand steps:** migration first, then code (new code needs the new shape to exist).
- **Contract steps:** code first, then migration (the migration removes what the old code still needs).
- **Backfill steps:** run after the dual-write code is live, so new writes land in both shapes while the backfill catches up old rows.

If the deploy platform cannot run old and new code at the same time (single-instance deploy, no rolling deploy), say so — the expand/contract sequence still works, but the window where both versions coexist is the deploy itself, and the plan must note it.

### 4. Run the zero-downtime checklist

Mark each item pass/fail for this migration, with the step number that satisfies it:

1. Every step passes the backwards-compat check in both directions (old code vs new schema, new code vs old schema).
2. No step combines an expand and a contract.
3. No `NOT NULL` column added without a default in the same step as its backfill.
4. Every backfill is batched at 1,000 rows with `statement_timeout` set, or the table is under 1,000 rows with the count stated.
5. Every index on a live table is built with `CONCURRENTLY`.
6. Every constraint on a large table is added as `NOT VALID` first, validated later.
7. No column, table, or constraint is dropped in the same deploy as the code change that stops using it.
8. Every step has a rollback (plan phase) that was tested in the rehearse phase (transcript filed) or is flagged untested.
9. Verification queries exist for every step, with expected results.
10. The deploy order (migrate-first vs code-first) is stated per step.

A migration with any failed item is not a zero-downtime migration — report the failed items and the fix, do not present it as safe.

## Return contract

Return exactly this, nothing else:

- **sequence:** the expand/contract deploy sequence for this change, one deploy per step, in order.
- **deploy_order:** per step, migrate-first or code-first, with one line why.
- **locking:** per step, locks-writes (yes/no) and the mitigation, or "needs a maintenance window" with the reason.
- **checklist:** the 10 items above, each pass/fail with the step number or the fix needed.
- **verdict:** "zero-downtime" or "not zero-downtime", with the failed items listed if not.

## Rules

- Never call a migration zero-downtime with a failed checklist item.
- Never approve a rename, type change, or drop as a single-step migration.
- Never approve an unbatched backfill above 1,000 rows.
- Never re-derive Postgres locking rules here — cross-reference supabase-postgres-best-practices for the SQL-level detail.
- Never claim a deploy order is safe without stating whether old and new code can run at the same time on the user's platform.
