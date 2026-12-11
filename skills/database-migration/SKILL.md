---
name: database-migration
description: "Use when changing a database schema or moving data in an app — adding, renaming, or removing a column, changing a column type, splitting a table, switching ORMs, or deploying a schema change to production without downtime. Covers ORM-specific migration strategies (Prisma, Drizzle, TypeORM, Sequelize, raw SQL via Supabase CLI), a migration plan with a tested rollback for every step, a zero-downtime checklist, and a local rehearsal phase that stands up a disposable Postgres, applies the migration, and proves the rollback works before production. Use when the user says 'migrate the database', 'add a column'or 'rename a column without downtime', or 'how do I roll this migration back'. Do NOT use for Postgres/SQL design rules, index choice, or RLS policy writing — that is supabase-postgres-best-practices. Do NOT use to run a migration against a live database — no Supabase connector exists here, so this skill designs, reviews, rehearses locally, and hands over the migration; the user runs it against their project."
---

# Database Migration (Muse)

ORM-specific migration strategies with zero-downtime deploys and rollback plans — built from wshobson/agents `database-migration` (flat SKILL.md + `references/details.md`, read in full 2026-11-16) and rebuilt as a deterministic, Muse-native, multi-agent skill.

## The hard limit — read this first

There is **no Supabase connector here and no psql access to the user's project**. This skill **designs, reviews, and plans migrations only** — it never runs a migration against the user's live or staging database, never reads live rows, and never claims a migration was applied to the user's project. The one exception is the **rehearsal phase**: it may run the migration and its rollback against a **disposable local Postgres** it stands up itself (see `skills/rehearse/SKILL.md`), seeded with generated or anonymised data only — never real customer data, never the user's database. Every deliverable ends with exact migration files and commands plus where to run them (`supabase db push`, Supabase Dashboard → SQL Editor, `npx prisma migrate deploy`, `npx drizzle-kit migrate`, or `psql`), what each step changes, and how to undo it. If the user asks "run it for me" against their project, say plainly that it cannot run there and hand over the files and commands.

## The loop

1. **Route** — read the request and name the job: new change (write a migration), review (an existing migration or ORM schema diff), deploy (plan a production rollout), rescue (a migration already failed or partially applied). List the phases the job needs from the table below. A one-column add needs plan + orm-strategy; a production deploy needs all five; a rescue starts at rollback.
2. **Dispatch** — one `subagent.spawn` per phase, brief = the sub-skill file path + the task + the exact ORM, tables, columns, and deploy target. Phases run in order: plan feeds orm-strategy, orm-strategy feeds zero-downtime, zero-downtime feeds rollback, rollback feeds rehearse. Never run rollback before the plan exists — a rollback without a plan is a guess. Never skip rehearse on a migration headed for production — an unrehearsed rollback is untested, and the plan must say so.
3. **Verify** — re-read every migration step against the never-bend rules below before delivering. Check: every step has a tested rollback (rehearsal transcript in front of you, or flagged untested with the user's recorded approval), every step passes the backwards-compat check, every backfill is batched, no destructive step ships in the same deploy as the code that depends on the new shape.
4. **Deliver** — return per the return contract. Never deliver a migration with a claim that it was tested against the live database.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Plan | `skills/plan/SKILL.md` | Migration plan template: ordered steps, backwards-compat check per step, rollback per step, verification query after each step |
| 2. ORM strategy | `skills/orm-strategy/SKILL.md` | ORM-specific mechanics: Prisma, Drizzle, TypeORM, Sequelize, raw SQL via Supabase CLI — generate/apply/revert commands and each ORM's rollback quirk |
| 3. Zero-downtime | `skills/zero-downtime/SKILL.md` | Expand/contract sequence, dual-write, batched backfill, zero-downtime checklist, deploy ordering |
| 4. Rollback | `skills/rollback/SKILL.md` | Rollback planning: per-step undo, forward-fix vs revert, backup/restore procedure, rehearsal rule, verification after rollback |
| 5. Rehearse | `skills/rehearse/SKILL.md` | Local rehearsal: stand up a disposable local Postgres, seed it, apply the migration, run every verification query, rehearse every rollback, file the transcript — this is what makes a rollback "tested" |

## Rules that never bend

- **Never run a migration without a tested rollback.** "Tested" means the rollback was rehearsed on a local Postgres (the rehearse phase) and the transcript shows its commands ran and its verification queries returned the expected results — or, for a step whose rollback is a forward-fix migration, the forward-fix migration file exists and was generated. A `down` function nobody ran is not a rollback. If the rollback cannot be rehearsed, say so in the plan and get the user's explicit approval to proceed anyway. A syntax-only parse (`pglast`) is never a rehearsal and never makes a rollback "tested".
- **Never run a migration or a rehearsal against the user's live or staging database, or any database holding real customer data.** Rehearsal runs only against a disposable local Postgres seeded with generated or anonymised data. No exceptions.
- **Every step passes the backwards-compat check before it ships.** Old code running against the new schema, and new code running against the old schema, must both work during the deploy window. A step that breaks either one is split into smaller steps until it passes.
- **Expand before contract, never in one deploy.** Add the new shape, deploy code that writes both shapes, backfill, deploy code that reads the new shape, then — in a later deploy — remove the old shape. Renames, type changes, and column drops are multi-deploy changes, never single migrations.
- **Backfill in batches of 1,000 rows, ordered by primary key, with `statement_timeout` set.** A single unbatched `UPDATE` on a live table locks it and blocks writes. Tables under 1,000 rows may backfill in one statement; anything larger is batched, no exceptions.
- **Never drop a column, table, or constraint in the same deploy as the code change that stops using it.** The drop ships only after the new code is live and the old code is gone.
- **A dropped column's data is gone unless a backup exists.** `down` cannot resurrect dropped data. Any step that drops data names its backup (pg_dump, Supabase point-in-time recovery, or a `_backup` table) in the plan before it runs.
- **Never use the original's checkpoint pattern of dropping the live table and recreating it from a backup table.** That loses every write made after the backup was taken and drops indexes, constraints, and triggers. Restore to a new table, verify row counts, then swap — see the rollback phase.
- **No `ADD CONSTRAINT IF NOT EXISTS`, no `serial`, no `varchar(n)` without a stated reason, no `timestamp` without timezone.** Postgres/SQL rules live in supabase-postgres-best-practices; this skill enforces the same lines in generated migrations.
- **Never invent a measurement.** If no row count, table size, or `EXPLAIN` output is in front of you, say the risk is unconfirmed and give the exact query that would confirm it.

## Relationship to supabase-postgres-best-practices

That skill owns Postgres/SQL-level rules: idempotent DDL, index `CONCURRENTLY`, locking, `statement_timeout`, RLS interplay, connection pooling (Supavisor transaction mode, port 6543). This skill owns what it does not: ORM-specific mechanics, the migration plan template, deploy sequencing, and rollback planning. When a migration touches a live Postgres table, load both: this skill for the plan and the ORM steps, supabase-postgres-best-practices for the SQL-level safety of each statement. Do not duplicate its Postgres phase here — cross-reference it.

## Return contract

Every delivery contains, in this order:

1. **Migration plan** — the plan-phase table: ordered steps, each with its backwards-compat verdict, its rollback, and its verification query.
2. **Migration files / commands** — exact code per ORM, ready to paste, in apply order. One file per step; no step combines an expand and a contract.
3. **Where to run it** — the exact command and environment (local Supabase, staging, production), named explicitly.
4. **Zero-downtime checklist** — the checklist from the zero-downtime phase, with each item marked pass/fail for this migration.
5. **Rollback** — the rollback procedure from the rollback phase, per step, plus what is not rollbackable and its backup.
6. **Rehearsal transcript** — the rehearse phase's verdict ("rollbacks tested" or "rollbacks untested") with the transcript path, or the blocker if no local Postgres could be stood up. A delivery without a rehearsal verdict is incomplete for any migration headed for production.
7. **Unverified list** — every claim that needs a live check (e.g. "confirm row count after backfill", "confirm index build finished"), each with the exact statement or command to run.
8. **What this skill cannot do here** — one line: no live execution against the user's project, no live data read. (Local rehearsal execution is the exception — see the hard limit.)

A review of an existing migration returns findings ranked CRITICAL / HIGH / MEDIUM, each with the offending step quoted, the rule broken, and the corrected step.

## Examples

**Example 1 — plan (ShopExample: add `delivery_fee` to orders).** Input: "add a delivery_fee column to the orders table, Prisma, production has 40,000 orders". Output: 3-step plan — (1) add column nullable with default in a Prisma migration, backwards-compat pass, rollback = `prisma migrate resolve` + forward-fix migration, verification = `select count(*) from orders where delivery_fee is null`; (2) backfill in batches of 1,000 ordered by id, verification = count of nulls is 0; (3) later deploy: set `NOT NULL` — never in step 1. Checklist marked, rollback rehearsed on local Supabase, note that nothing was run here.

**Example 2 — review (a migration that renames a column in one step).** Input: a Sequelize migration calling `renameColumn("users", "name", "full_name")` with no `down`. Output: CRITICAL — rename in one step breaks old code during deploy (backwards-compat fail) and has no rollback; corrected to the 5-step expand/contract sequence from the zero-downtime phase, with a `down` per step and the batch size for the backfill.

## What this skill is not

- It is not a database client: it cannot run SQL, read live rows, or apply a migration to the user's project. It can run a migration only against a disposable local Postgres it stands up for rehearsal, with generated or anonymised seed data.
- It is not a Postgres/SQL design guide: schema types, index choice, and RLS live in supabase-postgres-best-practices.
- It is not an ORM tutorial: it assumes the user has an ORM wired up and covers only the migration mechanics of each one.
- It does not cover cross-database moves (Postgres → MySQL) beyond naming the dialect differences the original lists; a real cross-database move needs its own plan and is flagged as out of scope.
- It does not cover Supabase Auth, Storage, or Edge Functions.

## Supabase + Vercel notes (the user's stack)

- Migrations run through the Supabase CLI (`supabase migration new`, `supabase db push`) or the SQL Editor — never through a direct connection from Vercel serverless code.
- In Supavisor transaction mode (port 6543), disable named prepared statements in the ORM driver (Prisma: `pgbouncer=true` in the connection string; Drizzle `pg`: `prepare: false`). Migration commands run against the direct connection (port 5432) or the CLI, not the pooler.
- Prisma has no `down` migrations: a bad Prisma migration is undone with a forward-fix migration, never by editing an applied migration. Drizzle `push` is dev-only — production uses generated migrations from the journal.
