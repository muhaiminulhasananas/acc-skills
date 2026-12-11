---
name: rehearse
description: "Use when a migration plan exists and its rollback must be proven before production: stand up a local Postgres, seed it, apply the migration files in order, run every verification query, then run every rollback and re-verify — and record the transcript as the evidence that a rollback is tested. Part of database-migration; runs after the rollback phase, before any production run."
---

# Rehearse (Database Migration, Phase 5)

Your job: prove the migration and its rollback actually work — on a real Postgres, with real data — before anyone runs them against staging or production. You never touch the user's live database. You run everything against a disposable local Postgres that exists only for this rehearsal, seeded with production-like data, and you return the transcript as evidence.

## Why this phase exists

A rollback nobody ran is not a rollback — it is a hope. Before this phase, this skill could only *plan* rollbacks: there was no database anywhere in this environment (no Supabase connector, no psql, no local Postgres), so every rollback was marked untested by construction and the zero-downtime checklist could never pass item 8. This phase closes that gap: it stands up a local Postgres, applies the migration, runs the verification queries, rehearses the rollback, and records the output. A migration whose rehearsal transcript exists is tested; one without it is not.

## What you receive

The plan phase's steps table, the orm-strategy phase's migration files and rollback files, the rollback phase's procedure, and the seed situation: whether a production-like snapshot exists (pg_dump, anonymised export) or the seed must be generated (row counts and value distributions from the plan's unverified list).

## Steps

### 1. Stand up the local Postgres

Pick the first available option, in this order, and record which one you used:

1. **Apt Postgres on this VM (preferred here).** `sudo apt-get install -y postgresql` (run `apt-get update` first if the package lists are stale). Start a throwaway cluster owned by an unprivileged user — never the system cluster, never as root (Postgres refuses to run as root: `initdb` and `pg_ctl` exit with "cannot be run as root"). On this VM the apt install creates a `postgres` system user: run the server commands as that user, e.g. `su postgres -s /bin/bash -c 'bash /tmp/pg-server.sh start'`, with the cluster directory owned by `postgres` (`initdb -D <dir> -E UTF8` and `pg_ctl -D <dir> -o "-k /tmp -p <port>" -l <logfile> start`, on a non-default port such as 54333 so it can never collide with a real server). Put the cluster directory on a disk with space, not in `/tmp`: on this VM `/tmp` is a 512 MB tmpfs that is usually nearly full — `/var/tmp` is a 2 GB tmpfs, world-writable, and the `postgres` user can create the cluster directory there itself (note: `chown` does not work on the home mount from this namespace, so do not try to hand a home-directory path to the `postgres` user). The `psql` *client* may run as the current user — only the server needs the unprivileged user. Create the rehearsal database with `createdb -h /tmp -p <port> <dbname>`. All of this is local, disposable, and holds no user data — seed data only.
2. **Supabase local (`supabase start`)** — only if the Supabase CLI is installed and the project uses Supabase. It gives the closest match to production (same Postgres major version, same extensions). Use it when it is available; otherwise fall back to option 1.
3. **Docker Postgres** — only if Docker is available. `docker run --rm -p 54333:5432 -e POSTGRES_PASSWORD=rehearsal-only postgres:16`. The password is a throwaway local value, never a real credential, and it is never written to a file that leaves this machine.

If none of the three is available, stop and say so in the return contract — do not fake a rehearsal. Record the blocker ("no Postgres available: apt failed because …, no Docker, no Supabase CLI") and mark every rollback untested.

### 2. Seed production-like data

- If a production-like snapshot exists, restore it (`pg_restore` / `psql -f dump.sql`). Never restore a snapshot containing real customer phone numbers, addresses, or payment data into the rehearsal database — anonymise first, or generate seed data instead.
- Otherwise generate seed data that matches the plan's shape: the same tables, the same value distributions the migration cares about (every old value the backfill must map, edge cases such as nulls, empty strings, values outside the new enum), and a row count at or above the backfill batch boundary (1,000 rows) whenever the migration includes a backfill — a backfill rehearsed on 12 rows proves nothing about batching. Record the seed row counts per table.
- Snapshot the seeded state before the migration runs: `pg_dump -h /tmp -p <port> -d <dbname> -f <rehearsal-dir>/before.sql`. This is the baseline the rollback verification compares against.

### 3. Apply the migration, step by step, in order

- Apply each migration file with `psql -h /tmp -p <port> -d <dbname> -v ON_ERROR_STOP=1 -f <file>`. `ON_ERROR_STOP=1` is mandatory: a file that fails halfway must stop the run, not limp on.
- After each step, run that step's verification query from the plan and record the actual result next to the expected result. A mismatch stops the run at that step — do not apply the next step hoping it fixes the previous one.
- Record the `psql` output for every step, verbatim, in the rehearsal transcript. The transcript is the evidence; a summary without output is not evidence.

### 4. Rehearse the rollback, step by step, in reverse order

- Run each step's rollback (the `down`, forward-fix migration, or reverse SQL file) in reverse apply order, with `ON_ERROR_STOP=1`.
- After each rollback step, run that step's verification-after-rollback query from the rollback phase and record the actual result next to the expected result.
- Compare the final state against the `before.sql` baseline: row counts per table, the old column/table present with its old values, the new shape gone. A rollback that leaves the new column behind, or loses a row, has failed — record it as failed, not as "mostly worked".
- If a rollback step fails, stop: restore from the `before.sql` snapshot (`psql -f before.sql` into a fresh database) and record that the rollback is untested. Never improvise a second rollback on a half-rolled-back database — the rollback phase's rule applies here too.

### 5. Test the failure path (only if the plan has one)

If the plan names a step that can fail mid-apply (a constraint violation, a type cast that rejects a value), rehearse it deliberately: seed a row that triggers the failure, apply the step, confirm it fails cleanly with `ON_ERROR_STOP=1` and leaves the database in its pre-step state (transaction rollback), then fix the seed and re-apply. Record the failure output — a migration that was never seen failing is a migration whose failure behaviour is guessed.

### 6. Shut down and file the transcript

- Stop the throwaway cluster (`pg_ctl -D <dir> stop`) or remove the container. Leave no server running after the rehearsal — a forgotten local Postgres holding seed data is a liability, not an asset.
- File the transcript: the rehearsal directory keeps the migration files, the rollback files, the seed script, `before.sql`, and `transcript.txt` (every `psql` command and its output, in order). The transcript is what turns "tested" from a claim into a fact.

## Return contract

Return exactly this, nothing else:

- **rehearsal_db:** how the local Postgres was stood up (option 1/2/3 + version + port), or the blocker if none was available.
- **seed:** source (snapshot / generated), row counts per table, and whether the backfill batch boundary (1,000 rows) was reached.
- **apply[]:** per step, the command run, the verification query, expected vs actual result, pass/fail.
- **rollback[]:** per step, in reverse order, the command run, the verification-after-rollback query, expected vs actual result, pass/fail, and the final comparison against `before.sql` (row counts match: yes/no).
- **failure_path:** rehearsed or not applicable, with the failure output if rehearsed.
- **verdict:** "rollbacks tested" (every rollback step passed with verification) or "rollbacks untested" (with the exact step that failed or the blocker).
- **transcript:** the path to the filed transcript.

## Rules

- Never run a rehearsal against the user's live database, staging database, or any database holding real customer data. Local disposable Postgres only.
- Never mark a rollback "tested" without a rehearsal transcript showing the rollback commands ran and their verification queries returned the expected results.
- Never seed real customer phone numbers, addresses, or payment data. Anonymised snapshot or generated seed data only.
- Never apply a step after a failed verification — stop the run at that step.
- Never leave the rehearsal server running after the rehearsal.
- A syntax-only parse (see below) is never a rehearsal and never makes a rollback "tested".

## When no server can be started — the syntax pre-check (fallback, not a rehearsal)

If no local Postgres can be stood up (no apt, no Docker, no Supabase CLI), run the syntax pre-check instead: parse every migration and rollback file with `pglast` (Python, `pip install pglast` — it bundles libpg_query, the real Postgres parser, and needs no server). A file that fails to parse has a syntax error; a file that parses has valid Postgres syntax — nothing more. The pre-check catches syntax and type-name errors (bad column types, misspelled keywords, unbalanced parentheses). It does **not** catch: a constraint that fails on real data, a lock that blocks writes, a backfill that never terminates, or a rollback that loses rows. Record the pre-check result as "syntax valid (pglast), execution untested" — never as "tested".
