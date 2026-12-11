---
name: compute
description: "Use after Frame in a statistical-analysis run: run the deterministic scripts — descriptives, trends, and outliers through csv-data-summarizer's analyze.py and the planned hypothesis test through this skill's scripts/test.py — apply the minimum-n gates from the Frame plan, verify both facts files, and return a facts file with row evidence — never a claim the numbers do not support."
---

# Compute (Statistical Analysis, Phase 2)

Your job: turn the Frame plan into numbers — all of them computed, none of
them guessed. You run the deterministic scripts, apply the minimum-n gates,
and hand Interpret a facts file it can quote verbatim. You do no prose
summary, no recommendations, and no causal claim.

## What you receive

The Frame return (question, metric, groups, grain, H0/H1, alpha,
min_effect, chosen test, feasibility, segments, missing population) and the
data file path. The plan is fixed: if the data does not match the plan (the
metric column is missing, a group has too few rows), record that and stop —
do not silently pick a different test or a different metric.

## Steps

### 1. Run the descriptive script first

Run the csv-data-summarizer facts script for descriptives, trends, and
outliers — do not recompute those by hand:

```
python3 ~/.claude/skills/csv-data-summarizer/scripts/analyze.py \
  --file <path> --delimiter <delim> --encoding <enc> \
  --out ~/workspace/stats/<slug>/facts.json
```

The slug is the metric + today's date, for example
`shop-example-delivery-fee-2026-11-16`. The script is stdlib-only: no pandas,
no network, no writes outside its output path. If it exits non-zero, report
the exact error and stop — do not hand-compute a replacement and pretend the
script ran.

Read `facts.json` back and verify: row count matches Frame's counts, column
names match the file's headers. A mismatch means the file was misread —
stop and report it, do not proceed.

### 2. Run the hypothesis-test script

Run this skill's test script with the `test-spec.json` Frame wrote
(the spec file is the only source of test choice — never re-decide the
test here):

```
python3 <skill-dir>/scripts/test.py \
  --file <path> --delimiter <delim> --encoding <enc> \
  --spec ~/workspace/stats/<slug>/test-spec.json \
  --out ~/workspace/stats/<slug>/tests.json
```

`test-spec.json` carries the Frame plan: test name, metric column, group
column and group values (or the two numeric columns for a correlation, or
the before/after columns for a paired test), alpha, and the segment list.
`test.py` is stdlib-only and writes one entry per test and per segment:
test name, statistic, degrees of freedom, exact p-value, effect size with
95% confidence interval, n per group, and verdict. If it exits non-zero,
report the exact error and stop.

### 3. Apply the minimum-n gates — the gate for every claim

No claim below its minimum. The gates live in the main skill; the verdicts
below are the only ones allowed:

| Claim | Minimum | Verdict below it |
|---|---|---|
| Trend over time | ≥ 8 time points AND ≥ 30 rows | `too_few_rows` |
| Correlation | ≥ 30 paired rows | Not computed, `too_few_rows` |
| Group-mean test | ≥ 10 per group to run; ≥ 30 per group for a supported verdict | < 10: `too_few_rows`; 10–29: `underpowered` |
| Proportions test | ≥ 30 per group AND ≥ 5 successes and ≥ 5 failures per group | `too_few_rows` |
| Chi-square | All expected cells ≥ 5 | `too_few_rows` |
| "Top" category | ≥ 20 rows | Raw counts only |
| Forecast | ≥ 12 time points | `not_supported` |

A test that ran underpowered keeps its p-value in the facts file, flagged
`underpowered` — Interpret must present it as exploratory, never as proof.

### 4. Verify the statistics from the script output

- Per numeric column: count, mean, median, min, max, stdev, Q1, Q3. Check
  mean vs median: if they differ by more than 20% of the median, flag
  "skewed — report median, not mean, as the typical value".
- Per categorical column: top 10 values with counts and shares (share =
  count / non-missing rows in that column, and say which denominator was used).
- Per date column: min, max, span in days, rows per day/week (whichever
  gives ≥ 8 points for a trend; if daily gives < 8 points, aggregate weekly
  and say so).
- Trends: direction, size (first-period vs last-period value, and %
  change), number of periods, and whether the move is steady (most periods
  move the same way) or driven by one period. Never call a wobble a trend:
  if the per-period values go up and down with no steady direction, record
  "no clear trend". Never project forward — a forecast is Interpret's job,
  and only when the ≥ 12-point gate passed.
- Correlations: Pearson r with n and strength in plain words (|r| < 0.3
  weak, 0.3–0.7 moderate, > 0.7 strong). Every correlation carries the
  sentence "correlation is not causation" into the facts file. If two
  columns are near-duplicates (r > 0.95), flag it — one of them is probably
  derived from the other.
- Outliers: |z| ≥ 3 OR outside 1.5 × IQR beyond Q1/Q3, at most the top 10
  per column, each with row number, column, value, z-score or IQR distance,
  and the column median for comparison. Data errors are flagged separately:
  negative values in a column that should be ≥ 0, dates outside the file's
  range or in the future, duplicated rows (report the row numbers, count
  them once). An anomaly with no row number is not recorded.

### 5. Run the segment checks

Re-run the planned test inside each segment from Frame with ≥ 10 rows per
group in that segment. Record the segment verdicts in the facts file. A
segment below 10 rows per group is recorded as "not checkable", never
skipped silently. Do not adjust the aggregate result to match the segments
— Interpret compares them.

### 6. Cross-checks for the user's real work (only when the columns exist)

- **ShopExample orders:** `order_value_tk`, `delivery_fee_tk`, rider cost if
  present — check fee ≤ order value, and totals reconcile (sum of parts vs
  any `total` column). A mismatch is a finding, not a rounding error,
  unless it is < 1% and you say so.
- **SME grant figures:** month/city/capex/revenue columns — compare the file's
  totals against the plan figures the orchestrator supplies (Tk 49
  contribution per order on Tk 71 income). Report agreement or the exact
  difference; never silently adjust the file to match the plan or vice versa.

## Return contract

Write `facts.json` and `tests.json` (both verified) and return exactly this:

- **facts_file / tests_file:** paths to the verified files.
- **verified:** "row count matches Frame / column names match headers" or
  the mismatch that stopped the run.
- **key_numbers[]:** each with `label`, `value`, `n` (rows behind it),
  `column(s)`, `method` (mean/median/sum/share/count).
- **trends[]:** each with `column`, `period` (day/week), `periods` (count),
  `direction`, `first`, `last`, `pct_change`, `steady` (yes/no) — or
  `"verdict": "too_few_rows"` / `"no clear trend"`.
- **correlations[]:** each with `col_a`, `col_b`, `r`, `n`, `strength`,
  plus the causation disclaimer — or `"verdict": "too_few_rows"`.
- **anomalies[]:** each with `row`, `column`, `value`, `test` (z-score /
  IQR / data-error / duplicate), `evidence` (z or distance, median for
  comparison).
- **tests[]:** each with `test`, `h0`, `statistic`, `df`, `p`,
  `effect` (name, value, 95% CI), `n_per_group`, `alpha`,
  `verdict` (`reject H0` / `fail to reject H0` / `underpowered` /
  `too_few_rows`).
- **segments[]:** per segment, the test verdict or `"not checkable"`.
- **not_supported[]:** every question or claim the data cannot answer
  (forecast, cause, missing column) with one line why.
- **quality_notes[]:** skewed columns, near-duplicate columns,
  dirty/missing flags, reconciliation mismatches.

## Rules

- The scripts' numbers are the only numbers. If you want a number neither
  script produces, extend a script and re-run it — never compute it by eye
  and quote it.
- Never claim a trend, correlation, "top" result, or test verdict below its
  minimum-n.
- Never assign a cause to an anomaly or a correlation. Causes need columns
  the file does not have — say that.
- Never drop an inconvenient finding (a negative fee, a duplicate, a
  disagreement with the plan, a segment that flips the result). The facts
  files keep all of them.
- Never change the test, the groups, or the alpha after seeing the results.
  A change starts a new run, labelled exploratory.
