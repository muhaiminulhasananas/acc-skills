---
name: compute
description: "Use after intake in a csv-data-summarizer run: run the deterministic facts script, compute statistics, trends, correlations and anomalies under fixed minimum-n rules, and return a facts file with row evidence — never a claim the numbers do not support."
---

# Compute (CSV Data Summarizer, Phase 2)

Your job: turn the intake report into numbers — all of them computed, none of
them guessed. You run the deterministic script, apply the minimum-n rules,
and hand Answer a facts file it can quote verbatim. You do no prose summary
and no recommendations.

## What you receive

The intake report (file path, delimiter, encoding, header, column types,
row counts) and the user's question, so you know which columns matter most.
You compute everything relevant; the question only sets priority, never the
conclusion.

## Steps

### 1. Run the deterministic script

- Run: `python3 <skill-dir>/scripts/analyze.py --file <path> --delimiter <delim>
  --encoding <enc> --out <facts-path>` where facts-path is
  `~/workspace/csv-summaries/<slug>/facts.json` (slug from the filename +
  today's date, e.g. `shop-example-orders-nov-2026-11-16`).
- The script is stdlib-only: no pandas, no network, no writes outside its
  output path. If it exits non-zero, report the exact error and stop — do
  not hand-compute a replacement and pretend the script ran.
- Read `facts.json` back and verify: row count matches intake's data rows,
  column names match intake's headers. A mismatch means intake or the script
  misread the file — stop and report it, don't proceed.

### 2. Minimum-n rules — the gate for every claim

No claim below its minimum. Below it, the facts file records
`"verdict": "too_few_rows"` and Answer must say "too few rows to tell".

| Claim | Minimum | Why |
|---|---|---|
| Any trend over time | ≥ 8 time points AND ≥ 30 rows | Fewer points is noise, not a trend |
| Correlation between two numerics | ≥ 30 paired (both non-missing) rows | Below that, r is unstable |
| "Top" / leading category | ≥ 20 rows total | A lead in 6 rows means nothing |
| Distribution shape (skew, bimodal) | ≥ 30 values | Shape needs data |
| Mean / median / share | ≥ 5 values (else report the raw values) | An average of 2 is just the two numbers |
| Period-over-period change (e.g. week vs week) | ≥ 3 periods with ≥ 10 rows each | One thin period is not a comparison |

### 3. Statistics (from the script output — verify, don't recompute by eye)

- Per numeric column: count, mean, median, min, max, stdev, Q1, Q3. Check
  mean vs median: if they differ by > 20% of the median, flag "skewed —
  report median, not mean, as the typical value".
- Per categorical column: top 10 values with counts and shares (share =
  count / non-missing rows in that column, and say which denominator you used).
- Per date column: min, max, span in days, rows per day/week (whichever gives
  ≥ 8 points for a trend; if daily gives < 8 points, aggregate weekly and say so).

### 4. Trends — only with the gate passed

- A trend is a change in the per-period aggregate (sum or mean — say which)
  across time. Report: direction, size (first-period vs last-period value,
  and % change), number of periods, and whether the move is steady (most
  periods move the same way) or driven by one period.
- Never call a wobble a trend: if the per-period values go up and down with
  no steady direction, record "no clear trend".
- Never project forward. 18 days of orders cannot predict December. If the
  user asks for a forecast, the facts file records `"forecast": "not_supported"`.

### 5. Correlations — with n, and never as causation

- Pearson r for each pair of numeric columns, only where n ≥ 30 paired rows.
  Report r, n, and strength in plain words (|r| < 0.3 weak, 0.3–0.7 moderate,
  > 0.7 strong). Every correlation carries the sentence "correlation is not
  causation" into the facts file so Answer cannot drop it.
- If two columns are near-duplicates (r > 0.95), flag it — one of them is
  probably derived from the other (e.g. `total` vs `subtotal + fee`).

### 6. Anomalies — always with row evidence

- Flag a numeric value as an outlier when |z| ≥ 3 (z from that column's mean
  and stdev) OR outside 1.5 × IQR beyond Q1/Q3. Report at most the top 10
  outliers per column, each with: **row number (intake base), column, value,
  z-score or IQR distance, and the column median for comparison**.
- Flag data errors separately from statistical outliers: negative values in
  a column that should be ≥ 0 (prices, fees, quantities), dates outside the
  file's stated range or in the future, duplicated rows (identical across all
  columns — report the row numbers, count them once).
- An anomaly with no row number is not recorded. An anomaly you cannot
  explain from the data is recorded as "unexplained — needs the user", not
  given a made-up cause.

### 7. Cross-checks for the user's real work (only when the columns exist)

- **ShopExample orders:** `order_value_tk`, `delivery_fee_tk`, rider cost if
  present — check fee ≤ order value, and totals reconcile (sum of parts vs
  any `total` column). A mismatch is a finding, not a rounding error, unless
  it is < 1% and you say so.
- **SME grant figures:** month/city/capex/revenue columns — compare the file's
  totals against the plan figures the orchestrator supplies (e.g. Tk 49
  contribution per order on Tk 71 income). Report agreement or the exact
  difference; never silently adjust the file to match the plan or vice versa.

## Return contract

Write `facts.json` (script output, verified) and return exactly this:

- **facts_file:** path to the verified `facts.json`.
- **verified:** "row count matches intake / column names match intake" or the
  mismatch that stopped the run.
- **key_numbers[]:** each with `label`, `value`, `n` (rows behind it),
  `column(s)`, `method` (mean/median/sum/share/count).
- **trends[]:** each with `column`, `period` (day/week), `periods` (count),
  `direction`, `first`, `last`, `pct_change`, `steady` (yes/no) — or
  `"verdict": "too_few_rows"` / `"no clear trend"`.
- **correlations[]:** each with `col_a`, `col_b`, `r`, `n`, `strength`, plus
  the causation disclaimer — or `"verdict": "too_few_rows"`.
- **anomalies[]:** each with `row`, `column`, `value`, `test` (z-score / IQR /
  data-error / duplicate), `evidence` (z or distance, median for comparison).
- **not_supported[]:** every question or claim the data cannot answer
  (forecast, cause, missing column) with one line why.
- **quality_notes[]:** skewed columns, near-duplicate columns, dirty/missing
  flags carried from intake.

## Rules

- The script's numbers are the only numbers. If you want a number the script
  does not produce, extend the script and re-run it — never compute it by
  eye and quote it.
- Never claim a trend, correlation, or "top" result below its minimum-n.
- Never assign a cause to an anomaly or a correlation. Causes need columns
  the file does not have — say that.
- Deep tier: the orchestrator re-runs this phase with the second file's
  intake report and cross-checks both facts files (same columns, same
  periods, totals that should agree). Report every disagreement in
  `quality_notes[]` with both values — never reconcile by editing a number.
- Never drop an inconvenient finding (a negative fee, a duplicate, a
  disagreement with the plan). The facts file keeps all of them.
