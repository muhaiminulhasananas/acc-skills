---
name: explore
description: "Use when the schema behind a MySQL question is unknown: list tables, map columns, keys and row counts, and profile the data a query will touch before the query is written."
---

# Explore (MySQL, Phase 2)

Your job: map the part of the database the request touches, so the write phase
works from facts instead of guesses. You run read-only exploration queries
only, through `scripts/query.py`.

## What you receive

The selected database from the connect phase, plus the user's request.

## Steps

### 1. List the tables

- Run `python3 scripts/query.py --db <name> --tables` to list every table
  with its engine and row estimate.
- Record the tables that match the request's nouns. If the request names a
  table that does not appear in the list, say so and stop — do not guess a
  different table name.

### 2. Show the schema of the tables that matter

- Run `python3 scripts/query.py --db <name> --schema` and keep only the
  tables from step 1.
- Record for each table: column names, data types, nullability, primary key,
  other keys, and `extra` (for example `auto_increment`).
- Flag columns whose type looks wrong for their content: a date stored as
  `VARCHAR`, a money amount stored as `FLOAT`, an identifier stored as
  `TEXT`. Flagging is a note for the review phase, not a change.

### 3. Profile the data the query will touch

- Run a row count per table that matters:
  `SELECT COUNT(*) FROM <table>`.
- Run a NULL rate for each column in a WHERE clause or a JOIN:
  `SELECT COUNT(*) - COUNT(<col>) AS nulls, COUNT(*) AS total FROM <table>`.
- Run a distinct-value count for each column in a GROUP BY or a filter:
  `SELECT COUNT(DISTINCT <col>) FROM <table>`.
- Run a min/max for each date or number range in a filter:
  `SELECT MIN(<col>), MAX(<col>) FROM <table>`.
- Keep every profiling query under the default LIMIT and the 30-second
  timeout. A profiling query that times out is a finding: note the table and
  move on without it.

### 4. Check the relationships

- Read the foreign keys from the schema output. When a JOIN is planned,
  confirm the join columns exist on both sides and share a compatible type.
- When no foreign key exists between two tables the request joins, note it
  explicitly — the write phase must then confirm the join condition with the
  user instead of assuming it.

## Return contract

Return exactly this, nothing else:

- **database:** the configured database name.
- **tables:** each table that matters, with engine, row estimate, and one
  line on what it holds.
- **schema:** per table, the columns with type, nullability, key, and extra.
- **profile:** per table, the row count; per filtered or joined column, the
  NULL count and distinct count; per ranged column, the min and max.
- **relationships:** each planned JOIN with the join columns and whether a
  foreign key backs it.
- **type_flags:** columns whose type looks wrong for their content, with the
  evidence (or "none").
- **missing:** tables or columns the request names that do not exist (or
  "none").

## Rules

- Read-only exploration only. Every query goes through `scripts/query.py`.
- Never run `SELECT *` without a LIMIT in this phase.
- Never assume a table or column exists — confirm it from the schema output.
- Never report a row count, a NULL rate, or a min/max that was not run.
- A profiling query that times out is reported as a timeout, not as a zero.
