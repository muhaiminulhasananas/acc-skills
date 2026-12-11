---
name: postgres-explore
description: "Phase 2 of postgres — map the database before querying it: list tables and columns, read constraints and row counts, and name exactly which tables answer the user's question. Use when the user asks what is in their database, which tables exist, or what a column means."
---

# Explore (Postgres, Phase 2)

Map the schema first. A query written against a guessed table is a wrong
answer with good formatting.

## Inputs

- The connected database name from the Connect phase.
- The user's question, in their words.

## Steps

1. **List tables.** Run:
   `python3 scripts/query.py --db <name> --tables`
   This reads `information_schema.tables` and excludes `pg_catalog` and
   `information_schema`. If more than 200 tables return, group the return by
   schema and list schemas first, then the tables in the schema the question
   needs.
2. **Show the schema of the tables the question touches.** Run:
   `python3 scripts/query.py --db <name> --schema`
   and keep only the tables named in the question or implied by it (users,
   orders, shops, riders for a ShopExample question). For each kept table
   record: column name, data type, nullable, and whether it is a primary or
   foreign key.
3. **Count rows where the count decides the query.** For each kept table run
   `SELECT count(*) FROM <table>;` — one statement per execution, never
   batched with a semicolon. A table with 0 rows changes the answer ("no
   data yet" is a finding, not an error). A table with millions of rows
   means the Query phase must filter before it aggregates.
4. **Read the constraints that shape the query.** For each kept table run:
   `SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid = '<table>'::regclass;`
   Record foreign keys (they name the JOINs), unique constraints (they name
   the safe GROUP BY keys), and check constraints (they name the valid
   values of a status column — use them instead of guessing status strings).
5. **Resolve ambiguous names before the Query phase.** If two tables could
   answer the question (`orders` vs `order_items`, `users` vs `customers`),
   state both, quote one distinguishing column from each, and ask the user
   to pick. Never pick silently.
6. **Stop at mapping.** This phase never writes a business query and never
   returns row data beyond counts. Its output is the map the Query phase
   reads.

## Return contract

Return to the coordinator:

- `tables:` the tables that answer the question, one line each with row
  count and one-sentence purpose.
- `columns:` for each kept table — column, type, nullable, key (PK/FK).
- `joins:` the foreign keys that connect the kept tables, as `a.col =
  b.col` pairs.
- `valid_values:` check-constraint values for any status or enum column the
  question filters on (quoted from the constraint, never guessed).
- `ambiguities:` unresolved name clashes, with the user's pick still needed.
- `not_checked:` any table or column the question might need that was not
  inspected, and why.

## Rules that never bend

- Every table and column name in the return comes from output actually
  seen, never from memory or a guess.
- A `SELECT *` is never the exploration method — name the columns first.
- System schemas (`pg_catalog`, `information_schema`) are excluded from
  table lists unless the user explicitly asks for them.
