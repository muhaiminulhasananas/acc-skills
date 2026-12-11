---
name: mssql-connect
description: "Phase 1 of the mssql skill — confirm a SQL Server connection exists, set up connections.json with the user, and enforce the read-only guardrails before any query runs. Use when a T-SQL query must actually execute and the connection state is unknown."
---

# Connect (MSSQL, Phase 1)

Confirm a live SQL Server connection exists before any query runs. No
connection means no execution — the phase ends with setup steps, never with
an invented host or database name.

## Inputs

- The user's request, naming the data they want.
- `~/.claude/skills/mssql/connections.example.json` (placeholder
  config — copy the shape, never the placeholder values).
- `~/.claude/skills/mssql/scripts/query.py` (the runner).

## Steps

1. Search memory with `muse.memory_search` for databases the user already
   described, so the user is not asked to repeat them.
2. Check whether `connections.json` exists in the skill directory or at
   `~/.config/mssql-connections.json` (run `ls` on both paths).
3. If no config file exists, stop and return the setup steps: copy
   `connections.example.json` to `connections.json`, fill in one entry per
   database with `name`, `description`, `host`, `port`, `database`, `user`,
   and `password`, then run `chmod 600 connections.json`.
4. If a config file exists, run `python3 scripts/query.py --list` and record
   every configured database name with its description.
5. Match the user's request to one database description (users/orders →
   the production entry, metrics/reports → the analytics entry, testing →
   the staging entry). If two entries match, list both with descriptions
   and ask the user to pick one.
6. Verify the chosen connection with `python3 scripts/query.py --db <name>
   --version` and record the `@@VERSION` output (edition and version).
7. Record the guardrails that apply to this connection: read-only user
   (`db_datareader` role), `encrypt: true` for Azure SQL, TDS version 7.4
   for Azure SQL and 7.3 for on-premises SQL Server 2016 and later.
8. Refuse any request to paste a password in chat; the user types
   credentials into `connections.json` themselves.

## Return contract

Return to the coordinator:

- `database:` the configured database name chosen, with its description.
- `version:` the `@@VERSION` output (or "not checked — no execution").
- `config_path:` where `connections.json` lives.
- `blocked:` the reason execution cannot proceed, when the connection is
  missing (or "none").
- `setup_steps:` the exact steps the user must take, when the connection is
  missing.

## Rules

- Never read, print, or repeat a password from `connections.json`.
- Never run a query against production before the user names the database.
- Never install `pymssql` without the user's approval; if it is missing,
  report the missing dependency and the install command.
- A config file with group or world read permission is reported as a
  warning, with the `chmod 600` fix, before any query runs.
