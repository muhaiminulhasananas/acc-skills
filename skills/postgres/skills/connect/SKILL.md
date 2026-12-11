---
name: postgres-connect
description: "Phase 1 of postgres — confirm or set up the read-only PostgreSQL connection before any SQL runs: find the config, check permissions, pre-flight the connection, and prove the read-only guard works. Use when a postgres job starts, when a connection fails, or when the user asks how to connect their database."
---

# Connect (Postgres, Phase 1)

Prove a safe connection exists before any SQL runs. No connection, no query
— the phase returns a setup sheet instead of guessing.

## Inputs

- The user's request (which database, what question it answers).
- Any connection detail the user already supplied (database name, host, or a
  `connections.json` they created). Never ask for a password.

## Steps

1. **Look for a config first, ask second.** Check, in this order:
   `~/.claude/skills/postgres/connections.json`,
   `~/.config/postgres-connections.json`, and a `DATABASE_URL` the user
   supplied through the secure connection flow. If one exists, use it. If
   none exists, do not invent one — go to step 5.
2. **Check the config's permissions.** The file must be readable only by its
   owner (`chmod 600`). If anyone else can read it, stop: tell the user to
   run `chmod 600 <path>` and re-run this phase. Never read the password
   value aloud, never print it, never copy it anywhere.
3. **Validate the config's shape.** Required fields: `name`, `host`,
   `database`, `user`, `password`. Optional: `port` (default 5432),
   `description` (what data it holds — used for auto-selection),
   `sslmode` (default `prefer`; `require` for any database outside the
   local network). Missing field: name it exactly and stop.
4. **Pre-flight the connection.** Run:
   `python3 scripts/query.py --db <name> --query "SELECT version();" --limit 1`
   Success proves the connection, the credentials, and the read-only session
   in one call. Then prove the guard: run
   `python3 scripts/query.py --db <name> --query "DELETE FROM pg_stat_statements WHERE true;" --dry-run`
   and confirm it is rejected before it reaches the database. Record the
   PostgreSQL version from the `SELECT version()` output.
5. **If no connection exists, return a setup sheet, not a query.** Hand the
   user `references/connections.example.json` as the template, the three
   setup steps (copy the template to `connections.json`, fill in their own
   values, `chmod 600 connections.json`), and the line "nothing was
   executed — no database connection is configured." For a Supabase project,
   say exactly where the connection string lives (Supabase Dashboard →
   Project Settings → Database → Connection string, direct connection on
   port 5432) and that the user pastes it themselves through the secure
   connection flow, never in chat.
6. **Pick the right database.** When several databases are configured, match
   the user's question to each `description` (users/orders → the app
   database; metrics/reports → the analytics database). If two descriptions
   match or none does, list the names and descriptions and ask the user to
   pick one. Never guess.

## Troubleshooting

| Symptom | Check first |
|---|---|
| Config not found | The three locations in step 1; the file must be named exactly `connections.json` |
| Authentication failed | Username and password in the config; the database user must exist and have `CONNECT` |
| Connection timeout | Host and port; firewall or VPN; the database must accept remote connections |
| SSL error | `sslmode: "require"` for hosted databases; `"disable"` only for a local database |
| Permission warning / refusal | `chmod 600` on the config file; the runner refuses a file others can read |
| `psycopg2` not installed | `pip install -r scripts/requirements.txt` |

## Return contract

Return to the coordinator:

- `database:` name and host (never the password), PostgreSQL version.
- `guard_proved:` yes/no — the dry-run write rejection was seen.
- `connection_ok:` yes/no, with the exact error when no.
- `setup_sheet:` only when no connection exists — template path + 3 steps.
- `next:` the database to use in the Explore or Query phase, or STOP when
  no connection exists.

## Rules that never bend

- No password is ever asked for, printed, or written by this phase.
- A connection that has not been pre-flighted is not used by the next phase.
- A write that the guard does not reject in dry-run is a bug — stop and
  report it, never work around it.
