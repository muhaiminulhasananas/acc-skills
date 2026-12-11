---
name: intake
description: "Use when starting a claude-ecom review, before any KPI is computed: run the CSV intake checks, map the columns, and produce a clean working copy with every dropped row accounted for."
---

# Intake (Claude-Ecom, Phase 1)

Your job: turn the raw CSV into a trustworthy working file. You compute no KPIs and you diagnose nothing. You return a clean file plus a verdict on what can and cannot be trusted.

## What you receive

The CSV path, the review folder path, the period it should cover, and the currency (Tk by default for the user's Bangladesh work).

## Steps

### 1. Read the file as received

- Read the header row and the first 5 data rows with `muse.read`. Record the exact column names, the row count (excluding the header), the file size, and the encoding problems you see (mojibake, a BOM, mixed delimiters).
- Never edit the original file. All cleaning happens in a copy.

### 2. Map the columns

Use `references/column-map.md` for the canonical names and the aliases it accepts. Map every column the file has; a column with no canonical match goes in `unmapped_columns` and is kept in the clean file untouched — never silently dropped.

Mapping runs in two tiers (from the original's loader):

- **Tier 1 — exact alias match** against the column-map table.
- **Tier 2 — fuzzy match** only for required columns still missing after
  Tier 1: token similarity against the alias set, boosted when the
  column's value type matches (date-like, currency-like, id-like).
  A Tier 2 mapping needs similarity ≥ 0.5 and is flagged in `intake.json`
  for the user to confirm — never silently trusted.

**Shopify detection:** when the file has `Name`, `Created at`, and
`Financial Status`, it is a Shopify export — use the Shopify mapping in
`references/column-map.md`.

**Deriving the order value:** when no order-value column exists but
`quantity` and a per-item price column do, derive
`order_value = quantity × item_price` per line and record the derivation
in `intake.json`. When neither exists, stop: the review cannot proceed.

Required for a review to proceed: an order identifier, a date, and an order value. If any of the three is missing and cannot be derived from another column, stop and report the gap — do not proceed to KPIs.

### 3. Run the intake checks

Run every check, and record the count for each:

| Check | Fail condition | Action |
| --- | --- | --- |
| Duplicate order IDs | same order ID on 2+ rows that are not separate line items | keep the first, move the rest to `excluded.csv` |
| Missing values | blank order value, date, or customer ID | count per column; rows missing order value or date go to `excluded.csv` |
| Bad dates | unparseable, or outside the stated period | rows with unparseable dates go to `excluded.csv`; out-of-period rows are flagged, kept, and reported |
| Non-positive values | order value ≤ 0, quantity ≤ 0 | rows go to `excluded.csv` unless the status column marks them as a refund or cancellation — then keep, and flag |
| Negative delivery cost | delivery cost < 0 | flag; keep only when a refund column explains it |
| Inconsistent status | status values outside the file's own set (delivered / cancelled / returned / refunded / pending) | list the unknown values verbatim; do not reclassify them |
| Mixed currency | a currency column or symbol that changes mid-file | flag; if it cannot be resolved to one currency, stop and report |

### 4. Write the clean copy

- Write `clean.csv` with canonical column names, one row per order line, dates in ISO form (YYYY-MM-DD), numbers without currency symbols or thousand separators.
- Write `excluded.csv`: every dropped row with its original row number (header = row 1) and the reason it was dropped.
- Write `intake.json` (see the return contract). The verdict is `proceed`, `proceed_with_caveats`, or `stop`.

### 5. Verdict rules

- `stop` when: a required column is missing, fewer than 30 usable rows remain, or the currency is mixed and unresolvable.
- `proceed_with_caveats` when: more than 5% of rows were excluded, any key column is more than 5% blank, or out-of-period rows exceed 10% of the file.
- `proceed` otherwise.

## Return contract

Return exactly this, nothing else:

- **file:** path, row count as received, row count in `clean.csv`, rows in `excluded.csv`.
- **columns:** the column map (original → canonical), plus `unmapped_columns`, plus which mappings came from Tier 2 (fuzzy) and any derived column (for example order_value derived as quantity × item_price).
- **data_coverage:** which trailing periods the data span supports (30d needs ≥ 45 days, 90d ≥ 120 days, 365d ≥ 400 days), computed here from the min/max date; the KPI phase recomputes it from the same dates and the two must agree.
- **data_quality[]:** warnings the report must mention — partial latest month, short span (< 90 days), limited span (< 365 days).
- **checks[]:** each check with its fail count and the original row numbers of the first 10 failures.
- **verdict:** proceed / proceed_with_caveats / stop, with one line why.
- **caveats[]:** anything the later phases must know (for example "delivery_cost blank on 12% of rows — delivery KPIs cover only the 88% with a value").

## Rules

- A dropped row without a recorded reason is a lost row — never drop silently.
- Never fill in a missing value with a guess or an average. Blank stays blank, and the KPI phase reports the coverage.
- Never reclassify a status value. Unknown statuses are listed verbatim for the user to explain.
