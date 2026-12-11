---
name: mssql-explore
description: "Phase 2 of the mssql skill — map a SQL Server database's tables, columns, keys, and row counts, and profile the data a query will touch, using INFORMATION_SCHEMA and the sys catalog views. Use when the schema is unknown or the query's tables have not been checked yet."
---

# Explore (MSSQL, Phase 2)

Map the schema before writing a query. A query written against an unmapped
schema guesses at column names and misses the index that decides its speed.

## Inputs

- The database name confirmed by the connect phase.
- The table or subject named in the user's request (or "unknown — list all
  tables" when the request names no table).

## Steps

1. List tables with `python3 scripts/query.py --db <name> --tables` and
   record the table names with their schemas.
2. Show the full schema with `python3 scripts/query.py --db <name>
   --schema` and record, for each table the request touches, the column
   names, data types, and nullability.
3. Run `SELECT COUNT(*) FROM <table>` for each table the query will touch
   and record the row count.
4. Find the keys and indexes with this query:
   `SELECT i.name AS index_name, i.type_desc, c.name AS column_name FROM
   sys.indexes i JOIN sys.index_columns ic ON i.object_id = ic.object_id
   AND i.index_id = ic.index_id JOIN sys.columns c ON ic.object_id =
   c.object_id AND ic.column_id = c.column_id WHERE i.object_id =
   OBJECT_ID('<schema>.<table>') ORDER BY i.name, ic.key_ordinal`.
5. Find the primary key and foreign keys with this query:
   `SELECT tc.CONSTRAINT_NAME, tc.CONSTRAINT_TYPE, kcu.COLUMN_NAME FROM
   INFORMATION_SCHEMA.TABLE_CONSTRAINTS tc JOIN
   INFORMATION_SCHEMA.KEY_COLUMN_USAGE kcu ON tc.CONSTRAINT_NAME =
   kcu.CONSTRAINT_NAME WHERE tc.TABLE_NAME = '<table>'`.
6. Profile the filter columns: run `SELECT DISTINCT <status_column> FROM
   <table>` for status or category columns, and `SELECT MIN(<date_column>),
   MAX(<date_column>) FROM <table>` for date columns, to learn the real
   values and ranges before the write phase filters on them.
7. Record any table under 1,000 rows as "small — a scan is normal", so the
   tune phase does not flag it later.

## Return contract

Return to the coordinator:

- `tables:` each table the request touches, with schema, row count, columns
  (name, type, nullable), primary key, and foreign keys.
- `indexes:` each index on those tables, with type and columns.
- `filter_values:` the distinct values and date ranges found in step 6.
- `unknowns:` any table or column the request names that does not exist in
  the schema.

## Rules

- Explore with read-only queries only; the runner rejects anything else.
- Never guess a column name — if the schema lacks the column the request
  names, report it as an unknown and stop the write phase from using it.
- Record the row count of every table the query touches; a query without a
  row count behind it has no tuning baseline.
