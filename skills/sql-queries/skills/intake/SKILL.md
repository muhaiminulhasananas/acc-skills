---
name: sql-queries-intake
description: "Phase 1 of sql-queries — turn the user's plain-language request into a written query intent covering grain, tables, filters, output columns, ordering, and limit, asking at most 3 clarifying questions before proceeding on stated assumptions. Use when starting any write, review, translate, or pattern job in sql-queries, and before any SQL is drafted."
---

# Query-Intent Intake (SQL Queries, Phase 1)

A query written from a vague request answers the wrong question correctly. This phase fixes the question before any SQL exists.

## Inputs

- The user's request, in their words.
- Any pasted SQL, schema, table list, or sample rows they supplied.
- The target dialect, when the user named one.

## Steps

1. **Name the job.** Write one line: write (new query), review (existing query), translate (one dialect to another), or pattern (a named analytical pattern: ranking, running total, cohort retention, funnel, deduplication).
2. **Extract what is already known.** List the tables, columns, filters, time window, and output the user stated. Quote their words for each item.
3. **Ask at most 3 clarifying questions.** Ask only about items that change the SQL: the grain (one row per what?), a missing filter or time window, an ambiguous column, the target dialect when it is not named. Never ask about formatting, naming style, or anything that does not change the result. If the user does not answer, proceed — do not stall the job.
4. **Write the intent.** Produce the intent record below. Every assumption is written down, never silently baked into the SQL.
5. **Hand off.** Return the intent record to the coordinator. Do not write SQL in this phase.

## Intent record

```text
job: write | review | translate | pattern
dialect: PostgreSQL | Snowflake | BigQuery | Databricks | (unnamed — see assumptions)
source_dialect: (translate jobs only)
grain: one row per <entity>
tables: <table> (<columns used>), one line each
filters: <condition>, one line each
grouping: <group-by columns> or none
output_columns: <column> AS <alias>, one line each
ordering: <column> <ASC|DESC>
limit: <n> or none
assumptions: <assumption>, one line each — each marked ASSUMED
unknowns: <item the user must confirm>, one line each
```

## Rules

- **At most 3 questions, then proceed.** A fourth question is never asked; the gap becomes an assumption in the intent record.
- **Assumptions are written, never hidden.** Every assumption appears in the intent record and again in the final delivery's unverified list.
- **Never invent schema.** A table or column the user did not name is written as `<placeholder>` in the intent record, never as a guessed real name.
- **A review job intakes the pasted query as the spec.** Record what the query claims to do, in one line, before judging it — the verification phase judges it against that claim.
- **A translate job intakes both dialects.** Record the source dialect from the pasted SQL or the user's words, and the target dialect from the user. When the target dialect is unnamed, ask once, then default to PostgreSQL and record that default as an assumption.

## Return contract

Return to the coordinator:

- `intent:` the completed intent record above.
- `questions_asked:` each question and the user's answer, or "unanswered — proceeded on assumption".
- `blockers:` items that stop the job entirely (no tables named and no schema supplied, no target dialect and no default accepted). A blocker is rare: most gaps become assumptions, not blockers.
