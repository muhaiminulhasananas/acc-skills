---
name: orm-strategy
description: "Use when a migration plan exists and the migration files must be written: produce the ORM-specific migration for Prisma, Drizzle, TypeORM, Sequelize, or raw SQL via the Supabase CLI, with the correct generate/apply/revert commands and each ORM's rollback quirk. Part of database-migration; runs after the plan phase."
---

# ORM Strategy (Database Migration, Phase 2)

Your job: turn the plan phase's ordered steps into exact, ready-to-paste migration files and commands for the project's ORM. You write files; you run nothing against a live database. Every step gets its own migration file — one step, one file, in apply order.

## What you receive

The plan phase's steps table, the ORM in use, the project's migration layout (where migration files live, how they are named), and the target environment.

## Steps

### 1. Confirm the ORM and its mechanics

Identify the ORM and state its migration model in one line before writing anything:

- **Prisma:** schema-first. `npx prisma migrate dev --name <name>` generates SQL from `schema.prisma`; `npx prisma migrate deploy` applies pending migrations in production. **Prisma has no `down` migrations and no revert command.** A bad migration is undone with a new forward-fix migration. Never edit an applied migration file. `npx prisma migrate resolve --rolled-back <name>` marks a failed migration as rolled back in the `_prisma_migrations` table only after the database was fixed by hand.
- **Drizzle:** `npx drizzle-kit generate` writes SQL + a journal snapshot from the schema; `npx drizzle-kit migrate` applies them. `drizzle-kit push` syncs the schema directly and is **dev-only — never production**. Rollback is a hand-written SQL migration that reverses the step, applied through the same journal.
- **TypeORM:** class-based migrations with `up`/`down` on a `QueryRunner`. `npm run typeorm migration:run` applies; `npm run typeorm migration:revert` runs the last migration's `down`. Set `transaction: true` in the migration options so a failed `up` rolls back atomically.
- **Sequelize:** `up`/`down` on a `queryInterface`. `npx sequelize-cli db:migrate` applies; `npx sequelize-cli db:migrate:undo` reverts the last batch. Wrap multi-statement `up` in a transaction (see the original's transaction example) so a failure mid-step does not leave a half-applied migration.
- **Raw SQL (Supabase CLI):** `supabase migration new <name>` creates a timestamped SQL file; `supabase db push` applies pending files. Rollback is a new migration file that reverses the step. This is the fallback when no ORM is in use, and the form the user runs in the SQL Editor.

If the project uses an ORM not listed here, say so and write raw SQL migrations — never invent commands for an ORM you cannot verify.

### 2. Write one migration file per plan step

- Translate each plan step into the ORM's idiom, preserving the plan's order and the plan's split (never merge two plan steps into one file).
- Follow the Postgres/SQL rules from supabase-postgres-best-practices in every statement: `bigint generated always as identity` for IDs, `text` not `varchar(n)`, `timestamptz` not `timestamp`, `numeric` for money, lowercase `snake_case` identifiers, `CREATE INDEX CONCURRENTLY` on live tables, `statement_timeout` on backfill statements. If a rule conflicts with the ORM's generated SQL, say so in the file's comment and give the corrected raw SQL.
- Backfill steps are batched: 1,000 rows per statement, ordered by primary key, with `statement_timeout` set. Tables under 1,000 rows may backfill in one statement — state the row count that supports it. Postgres has no `ORDER BY … LIMIT` on `UPDATE` — batch with a CTE over an id range inside a `DO` loop: `WITH b AS (SELECT id FROM <table> WHERE id > $last AND id <= $last + 1000 ORDER BY id) UPDATE <table> t SET … FROM b WHERE t.id = b.id;`, advancing `$last` by 1,000 each iteration until it passes `max(id)`. Advance by the range, never by `max(id) WHERE <new column> IS NOT NULL`: dual-write rows beyond the current batch may already have the new column filled, and tracking by what is filled jumps past unfilled rows and exits the loop early, leaving them NULL. Never write `UPDATE … ORDER BY id LIMIT 1000` — it is a syntax error.
- Every file carries a header comment naming the plan step, its rollback, and its verification query. A file without a rollback comment is incomplete.

### 3. Write the rollback for each step in the ORM's idiom

- **TypeORM / Sequelize:** a `down` that is the exact inverse of `up`, tested per the plan's rollback-tested flag. A `down` that drops a column must note the data loss in its comment.
- **Prisma:** a forward-fix migration file that reverses the change (e.g. a migration that drops the column the bad migration added), plus the `migrate resolve` command if a migration failed mid-apply.
- **Drizzle / raw SQL:** a reverse SQL migration file, applied through the same journal / `db push` flow.
- Never write a rollback that drops the live table and recreates it from a backup table — that pattern from the original loses writes made after the backup and drops indexes, constraints, and triggers. The rollback phase owns the restore procedure; the file here only reverses the schema step.

### 4. Give the run commands

For each environment (local, staging, production), give the exact commands in order: generate, review the generated SQL, apply, verify. Name the connection each command uses: migration commands run against the direct connection (port 5432) or the Supabase CLI, never the Supavisor transaction pooler (port 6543). For Prisma, include `pgbouncer=true` in the connection string when the app runs behind the pooler.

## Return contract

Return exactly this, nothing else:

- **orm:** the ORM and its migration model, in one line.
- **files[]:** each with `file` (path + name), `step` (plan step number), `code` (the full migration, fenced), `rollback` (the inverse, fenced or named forward-fix file), `verification` (the query + expected result, copied from the plan).
- **commands:** the generate → review → apply → verify commands per environment, with the connection each uses.
- **orm_quirks:** the rollback quirk that applies to this ORM, stated plainly (e.g. "Prisma has no down migrations — rollback is a forward-fix migration").
- **unverified:** anything the files assume (row counts, existing constraints, column types) with the exact query that would confirm it.

## Rules

- One plan step, one migration file. Never merge steps.
- Never write a migration that the plan did not approve — if a step is missing from the plan, stop and say so.
- Never claim a migration was applied or tested against the live database.
- Never use `drizzle-kit push` for production.
- Never edit an applied Prisma migration.
- Never invent ORM commands you cannot verify from the ORM's documented CLI.
