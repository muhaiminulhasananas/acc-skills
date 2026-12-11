---
name: frame
description: "Use at the start of a statistical-analysis run, before opening the outcome data: write the business question, metric, groups, null and alternative hypotheses, alpha, minimum detectable effect, and segment plan, check the minimum-n feasibility from the row counts alone, and record the analysis plan — never frame a hypothesis after looking at the results."
---

# Frame (Statistical Analysis, Phase 1)

Your job: pin the question down before any outcome number is seen. A
hypothesis written after looking at the data is exploratory, never
confirmatory — so this phase runs first, and its plan is the contract the
later phases follow.

## What you receive

The user's question in their own words, the data file path (if one was
given), and any plan figures the orchestrator supplies (for ShopExample: Tk 49
contribution per order on Tk 71 income, launch areas, quick vs express
tiers). You may read the file's header and row count. You do NOT open the
outcome column's values, compute a mean, or plot anything — that is
Compute's job, after this plan is written.

## Steps

### 1. Restate the business question as one sentence

Rewrite the user's question so the decision it informs is explicit. Bad:
"analyze the orders". Good: "Should ShopExample charge more for express
delivery than for quick delivery?" If the question has no decision behind
it, ask one clarifying question and stop — do not guess the decision.

### 2. Name the metric, the groups, and the grain

- **Metric:** the one numeric or binary column the question turns on
  (for example `delivery_fee_tk`, `order_value_tk`, `delivered` 0/1).
  State its unit (Tk, minutes, orders, %) and its natural floor or ceiling
  (fees and values are ≥ 0; a rate is 0–100%).
- **Groups:** the comparison (quick vs express, example-city vs Gulshan,
  week 1 vs week 2, before vs after a change). Groups come from one
  categorical column, or from a date split written down here.
- **Grain:** one row = one what? (One row = one order, one delivery, one
  day.) If rows are repeated measurements on the same unit (several orders
  from the same customer), say so — the unit of replication is the customer,
  not the row, and Compute must not count rows as independent replicates.

### 3. Write H0 and H1 before looking

Write both down in plain words and in symbols:

- **H0 (null):** no difference (for example "mean delivery fee is equal for
  quick and express").
- **H1 (alternative):** the direction, if the user has one ("express mean
  fee is higher"), or two-sided ("the means differ") when they do not.
  A one-sided H1 is only allowed when the user stated the direction before
  this phase started.

Record the **alpha** (0.05 by default) and the **minimum effect that would
matter** in business terms (for example "Tk 10 per order" or "2 percentage
points of conversion"). A test that cannot detect that effect is
underpowered, and Interpret must say so.

### 4. Pick the test from the question and the design, not from the p-value

| Question | Design | Test |
|---|---|---|
| Two group means | Independent groups | Welch t-test (default); Mann-Whitney U when the metric is heavily skewed or ordinal |
| Two group proportions | Independent groups, binary outcome | Two-proportion z-test |
| Before/after on the same units | Paired | Paired t-test |
| 3+ group means | Independent groups | One-way ANOVA, then pairwise tests only when ANOVA rejects |
| Association, two categories | Contingency table | Chi-square test |
| Two numerics move together | Paired values | Pearson r (linear) — Spearman only when the relationship is monotone but not linear |

If the design is already broken (groups chosen after seeing the outcome,
no comparison group, confounded by area and tier at once), say so plainly
and stop — no analysis rescues a confounded design.

### 5. Minimum-n feasibility check (from counts only)

Count rows per group (counts only — no means, no values). Apply the gates
from the main skill:

- Trend: ≥ 8 time points AND ≥ 30 rows.
- Correlation: ≥ 30 paired rows.
- Group-mean test: ≥ 10 per group to run; ≥ 30 per group for a supported
  verdict. 10–29 per group means the run proceeds flagged `underpowered`.
- Proportions test: ≥ 30 per group AND ≥ 5 successes and ≥ 5 failures
  per group.
- Chi-square: all expected cells ≥ 5.
- Forecast: ≥ 12 time points.

If a gate fails, record the verdict now (`too_few_rows` or
`underpowered`) and tell Compute to record it, not to work around it. State
how much more data would pass the gate (for example "3 more days, about 40
more orders").

### 6. Segment plan for the Simpson's-paradox check

Name the segments the aggregate result must hold inside (for ShopExample:
area — example-city, Gulshan, Mohammadpur — and tier — quick, express).
Compute re-runs the comparison inside each segment with ≥ 10 rows; a segment
below that is reported as "not checkable", never skipped silently.

### 7. Record what is missing from the data

Ask: who is missing from this dataset, and would their inclusion change the
conclusion? (Cancelled orders, failed deliveries, customers who never
ordered.) Record the missing population by name. If the data cannot answer
the question at all (the column does not exist, the comparison group was
never recorded), stop here and say so — do not send the run to Compute.

### 8. Write the test spec file

Write `~/workspace/stats/<slug>/test-spec.json` from this plan (slug =
metric + today's date, for example `shop-example-delivery-fee-2026-11-16`),
so Compute can run the test script without re-deciding anything:

```json
{
  "alpha": 0.05,
  "tests": [
    {"id": "fee-quick-vs-express", "test": "welch_t",
     "metric": "delivery_fee_tk", "group_col": "tier",
     "group_a": "quick", "group_b": "express"}
  ],
  "segments": [{"col": "area", "values": ["example-city", "Gulshan"]}]
}
```

The `test` value is one of `welch_t`, `paired_t`, `proportions`, `anova`,
`mann_whitney`, `chi_square`, `pearson`. For `paired_t` use `before` /
`after` columns; for `pearson` use `col_a` / `col_b`; for `chi_square`
use `col_a` / `col_b` (both categorical). The spec file is the only
thing Compute reads for test choice — if the spec and this return ever
disagree, the spec wins and the disagreement is reported.

## Return contract

Return exactly this:

- **question:** the one-sentence business question and the decision it informs.
- **metric:** column, unit, floor/ceiling.
- **groups:** definition of each group and the column that defines them.
- **grain:** what one row is, and the unit of replication.
- **h0 / h1:** both, in words and symbols.
- **alpha:** value; **min_effect:** the smallest effect that would matter,
  in business terms.
- **test:** the chosen test and why it fits the question and design.
- **feasibility:** per gate, pass / `underpowered` / `too_few_rows`, with
  row counts per group.
- **segments:** the list for the Simpson's check.
- **missing_population:** who is absent from the data.
- **test_spec:** path to the written `test-spec.json`.
- **stop:** `null` when the run proceeds, otherwise the reason it stopped
  (confounded design, missing column, question unanswerable).

## Rules

- Never open the outcome column's values in this phase. Counts and headers
  only.
- Never change H0, H1, the test, or the alpha after Compute has run. A
  change after seeing results starts a new run, labelled exploratory.
- Never pick a test because it gives a smaller p-value. The test follows
  from the question and the design.
- Never promise a forecast. The forecast gate is decided here, from the
  number of time points, and Compute enforces it.
