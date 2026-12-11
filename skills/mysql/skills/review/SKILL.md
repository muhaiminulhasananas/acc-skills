---
name: review
description: "Use before any MySQL query runs, and whenever a MySQL schema must be judged: check a query or a schema for correctness, safety, and design flaws, and return a pass/fail verdict with the evidence for each finding."
---

# Review (MySQL, Phase 4)

Your job: check the write phase's query — or a schema the user hands you —
for correctness, safety, and design flaws, before it runs or ships. You run
no query against user data in this phase except `SELECT VERSION()` and
`EXPLAIN` through `scripts/query.py`. You return a verdict, not a rewrite:
when a check fails, name the fix and hand the query back to the write phase.

## What you receive

The query from the write phase (or a schema definition from the user), plus
the explore phase's schema map.

## Steps

### 1. Correctness checks

- Confirm every table and column in the query exists in the explore phase's
  schema map.
- Confirm every JOIN condition matches columns of compatible type on both
  sides.
- Confirm every non-aggregated SELECT column appears in the GROUP BY.
- Confirm the WHERE clause filters what the intent line says it filters —
  read the intent line, then read the WHERE clause, and compare them.
- Confirm the ORDER BY matches the "top N" or "latest" claim in the request.
  A "latest 10" request with no ORDER BY fails this check.
- Confirm the LIMIT is present and within the 10,000-row cap, unless the
  query is a whole-table aggregate.

### 2. Safety checks

- Confirm the query starts with SELECT, WITH, SHOW, DESCRIBE, or EXPLAIN
  after leading comments are stripped. Anything else fails.
- Confirm the query holds exactly one statement. A semicolon outside a
  string literal fails this check.
- Confirm the query holds no `INTO OUTFILE`, `INTO DUMPFILE`, `INTO @var`,
  or `LOAD_FILE(`. Any of those fails this check.
- Confirm no user-supplied value is pasted into the query text unescaped.
  A value that came from the user appears as a literal the agent wrote, and
  the review notes it. For application code, the review demands a prepared
  statement with bound parameters instead of string concatenation.
- Confirm the query runs against the database the connect phase selected,
  not a different one.

### 3. Schema design checks (when a schema is under review)

- Every table has a primary key. A table without one fails.
- Primary keys are a compact type: `BIGINT UNSIGNED AUTO_INCREMENT` or a
  short fixed-length key. A `VARCHAR(255)` primary key fails unless the
  reviewer records why it is required.
- Foreign keys exist for every relationship the application relies on, with
  the same type on both sides.
- Text uses `utf8mb4` with an explicit collation (`utf8mb4_unicode_ci`).
  `utf8` (3-byte) fails: it cannot store emoji and some Bengali text forms.
- Money uses `DECIMAL(10,2)` or wider. `FLOAT` or `DOUBLE` for money fails.
- Dates use `DATE`, `DATETIME`, or `TIMESTAMP`. A date stored as `VARCHAR`
  fails.
- Columns that the application filters or joins on have an index, or the
  review records why the table is small enough not to need one (under 1,000
  rows).
- `TEXT` and `BLOB` columns are not indexed and not used as join keys.
- No column stores a list of values as comma-separated text. A list belongs
  in a child table.
- `NULL` is allowed only where "unknown" is a real state for that column. A
  `NOT NULL` column with a `DEFAULT` is preferred for flags and counters.

### 4. Readability checks

- Columns are named explicitly — `SELECT *` fails.
- Aliases are short and match their tables.
- The query fits the shape the intent line describes: no extra tables, no
  extra filters, no missing filter.

### 5. Verdict

- **PASS** — every check holds. The query may run.
- **FAIL** — one or more checks fail. List each failed check with the exact
  line, the evidence, and the fix. The query does not run until the write
  phase applies the fix and review passes it again.

## Return contract

Return exactly this, nothing else:

- **verdict:** PASS / FAIL.
- **checks:** each check with pass/fail and one line of evidence.
- **failed:** for each failure, the check name, the quoted line, and the fix
  (or "none" when the verdict is PASS).
- **schema_findings:** design findings when a schema was reviewed, each with
  the table and column (or "not reviewed").
- **risk:** the highest-risk finding in one line (or "none").

## Rules

- A failed safety check blocks execution. No exception, no override.
- Never rewrite the query in this phase — name the fix and return it to the
  write phase.
- Never approve a query whose tables or columns were not confirmed by the
  explore phase.
- Never claim a check passed without the evidence line behind it.
