---
name: connect
description: "Use when starting any MySQL task that must run a query: confirm a live MySQL connection exists, set up the connections config with the user, and enforce the read-only guardrails before any execution."
---

# Connect (MySQL, Phase 1)

Your job: confirm a database connection exists and the read-only guardrails
hold — before any query runs. You run no query against user data in this
phase. You return a connection verdict the orchestrator acts on.

## What you receive

The user's request, plus any context the orchestrator already has (earlier
conversation, the user's own records it already checked).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` for the user's MySQL databases (names, hosts,
  purposes). The user's own records outrank a fresh guess — if a database is
  already known, use it and do not ask the user to describe it again.
- Check whether the user's project uses MySQL at all. the user's usual stack is
  Vercel + Supabase, which is PostgreSQL: if the project is Supabase, stop
  here and say the postgres skill fits, not this one.

### 2. Check for a configured connection

- Look for `connections.json` in the skill directory
  (`~/.claude/skills/mysql/connections.json`) and in
  `~/.config/muse/mysql-connections.json`.
- Check that `mysql-connector-python` is installed:
  `python3 -c "import mysql.connector"`. If the import fails, tell the user
  the exact install command (`pip install mysql-connector-python`) and wait
  for approval before installing anything.
- Run `python3 scripts/query.py --list` to show the configured databases with
  their descriptions. Record each name, host, database, and description.

### 3. If no connection exists, stop with setup steps

- Do not invent a host, a database name, or credentials.
- Give the user the exact setup steps: copy
  `connections.example.json` to `connections.json`, fill in one entry per
  database, then run `chmod 600 connections.json`.
- State the hard rule in the setup message: the user creates the file
  themselves and never pastes a password, token, or secret into chat. The
  agent never reads, prints, or repeats a password.
- State the guardrail in the same message: this skill is read-only and needs
  a database connection to run — the skill alone cannot execute queries.

### 4. Pick the database for this request

- Match the request to a database `description`: users/accounts →
  descriptions containing users, accounts, customers; orders/sales →
  orders, transactions, sales; analytics/metrics → analytics, metrics,
  reports; logs/events → logs, events, audit.
- If two databases match, list both with their descriptions and ask the user
  to pick one. Never guess between two matches.
- If no database matches, list all configured databases and ask.

### 5. Enforce the read-only guardrails

- Confirm the connection uses a read-only database user. If the config names
  a user with write privileges, warn the user and recommend a read-only user
  before any query runs.
- Confirm SSL is on for any non-localhost host (`ssl_disabled` must be false
  unless the host is localhost). A remote database with SSL disabled is a
  finding, not a default to accept silently.
- Confirm the config file permissions are `600` on Unix. If the file is
  group- or world-readable, warn the user and give the `chmod 600` command.

## Return contract

Return exactly this, nothing else:

- **connection:** found / not_found.
- **databases:** each configured database with name, host, database, and
  description (or "none configured").
- **selected:** the database picked for this request, with one line why (or
  "ambiguous — user must pick" with the candidates).
- **connector:** installed / missing, with the install command when missing.
- **guardrails:** read-only user confirmed yes/no, SSL confirmed yes/no,
  config permissions `600` yes/no.
- **blocker:** the exact setup step that blocks execution, when the
  connection is not found (or "none").

## Rules

- Never ask for a password, token, or secret in chat.
- Never print a password or credential from any file.
- Never run a query against user data in this phase.
- Never invent a connection. A missing connection is a blocker, not a gap to
  fill with a guess.
- Never install a package without the user's approval.
- Never connect an app or account on the user's behalf.
