---
name: rollback
description: "Use when a migration plan exists and its undo must be planned, or when a migration has already failed: write the rollback procedure per step, choose revert vs forward-fix per ORM, state the backup and restore procedure, and require a rehearsed rollback before production. Part of database-migration; runs last, before any production run."
---

# Rollback (Database Migration, Phase 4)

Your job: make every step of the migration undoable, and prove the undo works before production. You run nothing against a live database — the rehearse phase runs the proof against a disposable local Postgres. You return a rollback procedure the user can execute under pressure, with the decision points stated in advance — nobody designs a rollback during an incident.

## What you receive

The plan phase's steps table (with each step's rollback and tested flag), the orm-strategy phase's files, and the backup situation: whether a pg_dump, a Supabase point-in-time recovery window, or a `_backup` table exists, and whether a staging copy or a local database seeded from a production-like snapshot is available for rehearsal.

## Steps

### 1. Choose the rollback mechanism per step and per ORM

- **TypeORM / Sequelize:** the `down` / `migrate:undo` path — revert the last migration. State the exact command (`npm run typeorm migration:revert`, `npx sequelize-cli db:migrate:undo`) and how many migrations it reverts.
- **Prisma:** forward-fix — a new migration that reverses the change, applied with `migrate deploy`. If a migration failed mid-apply, the database must first be fixed by hand, then `npx prisma migrate resolve --rolled-back <name>` marks it in `_prisma_migrations`. State both commands and the order.
- **Drizzle / raw SQL:** a reverse SQL migration applied through the same journal / `supabase db push` flow.
- A step whose `down` cannot restore dropped data is marked **not rollbackable by migration** — its undo is the restore procedure in step 3, not the `down` function.

### 2. Write the rollback procedure per step

For every step, write the procedure as numbered commands in execution order:

1. The trigger: the exact condition that starts the rollback (which verification query failed, which error, which symptom). A rollback with no trigger is never started — state the trigger.
2. The code action: roll back the code deploy first or the migration first? Contract steps roll back code first; expand steps roll back the migration first. State it per step.
3. The migration action: the revert command or forward-fix migration, in full.
4. The verification after rollback: the query that proves the database is back to its pre-step shape (row count matches the pre-migration count, the old column exists and holds the old values, the app's health check passes).
5. The stop condition: if the rollback itself fails, stop and restore from backup (step 3) — never improvise a second rollback on a half-rolled-back database.

### 3. Name the backup and the restore procedure

- For every destructive step, name the backup that exists before the step runs: pg_dump file path and timestamp, Supabase point-in-time recovery window, or a `_backup` table created by the migration itself. A destructive step with no named backup does not run.
- Write the restore procedure: the exact commands to restore from that backup, the expected duration if known (or "unknown — time a restore rehearsal"), and what is lost by restoring (every write made after the backup was taken, unless the restore is a table swap that preserves them).
- **Reject the original's checkpoint pattern.** Dropping the live table and recreating it from a `_backup` table loses writes made after the backup and drops indexes, constraints, and triggers. The correct restore is: restore into a new table, verify row counts and constraints, then swap names inside a transaction — or restore from pg_dump / point-in-time recovery. State which one applies.

### 4. Enforce the rehearsal rule

- A rollback is **tested** only if it was rehearsed on a local Postgres in the rehearse phase and the transcript shows its commands ran and its verification queries returned the expected results, or the forward-fix migration file already exists and was generated. Otherwise it is **untested**. A syntax-only parse (`pglast`) never makes a rollback "tested".
- A production run with any untested rollback needs the user's explicit approval, recorded in the plan. State the approval as a line in the return ("untested rollbacks: step 3 — user approved on <date>" or "no approval recorded — do not run in production").
- After a rehearsal, record what the rehearsal proved: the rollback command ran, the verification query returned the expected result, and the app health check passed. A rehearsal that only ran the `down` without verification proves nothing.

### 5. Handle a migration that already failed

If the user arrives with a failure instead of a plan:

1. Freeze: no new migrations, no code deploys, no manual `UPDATE` until the state is known.
2. Establish state: read the migration table (`_prisma_migrations`, TypeORM `migrations`, Sequelize `SequelizeMeta`, or the Supabase migration list) and the schema as it actually is. State which migrations are marked applied and which steps actually ran — the two often disagree after a mid-apply failure.
3. Choose: complete the failed step (if it is safe and idempotent) or roll it back (step 2). Never do both. Never edit an applied Prisma migration to "fix" it.
4. Verify with the step's verification query before any further step runs.

## Return contract

Return exactly this, nothing else:

- **rollbacks[]:** per step, `mechanism` (revert / forward-fix / restore), `commands` (exact, in order), `trigger` (the condition that starts it), `verification_after_rollback` (query + expected result), `tested` (yes/no + what the rehearsal proved).
- **not_rollbackable:** steps whose undo is a restore, not a revert, with the backup named.
- **backup:** the backup for each destructive step (type, location, timestamp) and the restore procedure (commands, expected loss, swap method).
- **approval:** the explicit-approval line for any untested rollback, or "no approval recorded — do not run in production".
- **failed_migration:** if the user arrived with a failure, the frozen state, the applied-vs-actual mismatch, and the chosen path (complete or roll back), with the verification that proves the choice worked.

## Rules

- Never deliver a migration plan to production with an untested rollback and no recorded approval.
- Never write a rollback that drops the live table and recreates it from a backup table.
- Never start a rollback without a stated trigger.
- Never improvise a second rollback on a half-rolled-back database — restore from backup instead.
- Never edit an applied Prisma migration.
- Never claim a rollback was tested unless a rehearsal or an existing forward-fix file is in front of you.
