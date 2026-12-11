---
name: postgres-query
description: "Phase 3 of postgres — write, review, and run the read-only query: build the SELECT from the explored schema, review it against the safety checklist, execute it through the guarded runner, and return rows with counts. Use when the user asks for data from their database or hands over SQL to run."
---

# Query (Postgres, Phase 3)

Write the query from the map, review it line by line, then run it through
the guarded runner — never any other way.

## Inputs

- The connected database name from the Connect phase.
- The Explore phase's map (tables, columns, joins, valid status values).
- The user's question, in their words.

## Steps

1. **Write the SELECT from the map only.** Use only tables, columns, and
   status values the Explore phase returned. Join only on the foreign keys
   it listed. Filter dates with `timestamptz` comparisons
   (`created_at >= current_date - interval '1 day'`), never with string
   matching on a timestamp.
2. **Parameterize user input.** Any value the user supplied (a name, an
   email, a status, a date) goes in as a `%s` placeholder with the value
   passed separately — never interpolated into the SQL string. If the runner
   call cannot pass a parameter, quote the value with the runner's escaping
   and flag the query MEDIUM in review.
3. **Review before running — the checklist.** Read the query once, slowly,
   against every item. Any failure stops the run until it is fixed:
   - [ ] Starts with `SELECT`, `WITH` (read-only CTE only), `SHOW`, or
     plain `EXPLAIN`. No write keyword anywhere, including inside a CTE.
   - [ ] Exactly one statement — no semicolon except the trailing one.
   - [ ] No `EXPLAIN ANALYZE` (it executes the query — Tune phase only,
     with explicit user approval).
   - [ ] A `LIMIT` is present, or the runner will add `--limit 100`.
   - [ ] Every `JOIN` has an `ON` condition on a listed foreign key — no
     accidental cross join.
   - [ ] Every `GROUP BY` column is either grouped or aggregated — no bare
     column next to an aggregate.
   - [ ] No `SELECT *` on a table with more than 20 columns — name the
     columns the user asked for.
   - [ ] Money uses `numeric` columns, never a `float` cast; dates use
     `timestamptz`, never a text cast.
4. **Dry-run first when the query is new or complex.** Run
   `python3 scripts/query.py --db <name> --query "<sql>" --dry-run`
   and confirm the guard accepts it. A rejection names the forbidden
   keyword — fix the query, never the guard.
5. **Execute through the runner only.** Run:
   `python3 scripts/query.py --db <name> --query "<sql>" --limit 100`
   (or `--format json` when the user asked for JSON). Never run SQL through
   `psql`, a notebook, or any other channel in this skill — the runner is
   the only path that enforces the read-only session, the 30-second
   timeout, and the 10,000-row cap.
6. **Read the result, then answer.** Record the row count, the truncation
   flag, and the columns returned. If 0 rows return, say so and check the
   filter values against the Explore phase's valid values before concluding
   "no data". If the cap hit, say `[truncated at 10,000]` and narrow the
   query (add a date filter or a stricter `WHERE`) instead of silently
   reporting a partial total — a truncated `count(*)` is not a count.

## Return contract

Return to the coordinator:

- `sql:` the exact query that ran, in a fenced `sql` block.
- `database:` name; `executed_live:` yes/no (`--dry-run` counts as no).
- `rows:` the result table (or JSON), row count, truncation flag.
- `answer:` one or two sentences answering the user's question.
- `review_findings:` findings ranked CRITICAL / HIGH / MEDIUM, each with
  the offending line quoted, the rule broken, and the corrected SQL — empty
  when the review passed clean.
- `unverified:` claims that need a live check, each with the exact
  statement to run.

## Rules that never bend

- The runner is the only execution path. No exception, ever.
- A refused query is fixed, never forced — the guard is never bypassed,
  disabled, or edited to accept the query.
- Row counts come only from output actually seen. A truncated result is
  labelled truncated; it is never reported as complete.
