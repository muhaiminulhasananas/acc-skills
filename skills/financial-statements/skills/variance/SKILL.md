---
name: variance
description: "Use after the statements are built: compute period-over-period dollar, percent and basis-point variances, flag material variances against fixed thresholds, decompose drivers, and write the narrative for each material variance."
---

# Variance (Financial Statements, Phase 3)

Your job: compare the current period against prior period, prior year and budget, flag what is material, and explain why. You change no statement figure — if a figure looks wrong, report it to the reconcile phase.

## What you receive

The build phase's return (statements path, mapping, not-provided list) plus the comparison-period statements. Read both periods' statements in full before computing anything.

## Formulas — fixed, no exceptions

- **Dollar variance:** current − prior (or current − budget).
- **Percent variance:** (current − prior) / |prior| × 100. Prior = 0 → `n/m`. Never divide by zero, never invent a percent.
- **Margin / ratio change:** basis points (1 bp = 0.01 percentage point).
- **Favourable / unfavourable** is judged against profit, not against the sign: higher revenue is favourable, higher cost is unfavourable, a lower cost is favourable.
- Recompute every variance with `python3` via `muse.exec` from the statement figures. Hand-computed variances are not trusted.

## Materiality thresholds — scaled to the entity

Set the thresholds from the entity's size at the start of the phase and state them in your return. The table below is calibrated in Tk for a Bangladesh entity (ShopExample default). For an entity reporting in another currency, convert the revenue bands to that currency at a stated rate and scale the dollar thresholds by the same factor — never apply Tk thresholds to USD figures unchanged. Defaults:

| Entity size (annual revenue) | Dollar threshold | Percent threshold |
|---|---|---|
| Start-up / pre-scale (e.g. ShopExample early months, < Tk 10 lakh/yr) | Tk 10,000 | 15% |
| Small (Tk 10 lakh – Tk 1 crore/yr) | Tk 50,000 | 10% |
| Medium (Tk 1 – 10 crore/yr) | Tk 5,00,000 | 10% |
| Large (> Tk 10 crore/yr) | Tk 50,00,000 | 5% |

A variance is **material** when it breaches the dollar OR the percent threshold for its line-item size band. A material variance must be investigated and narrated; a non-material variance is listed in the table and not narrated. For ShopExample, use the start-up band until revenue says otherwise — and use the SME grant plan figures as the budget comparison whenever they exist for the period.

## Steps

### 1. Build the variance table

For every income-statement line item (and the key balance-sheet and cash-flow lines the user asked about), produce one row:

| Line item | Current | Prior | Variance ($) | Variance (%) | Budget | Budget var ($) | Direction | Material? |
|-----------|---------|-------|-------------|-------------|--------|---------------|-----------|-----------|

Append the table to `~/workspace/finance/<entity>-<period>/variance.md`. Every figure in it traces back to a statement figure, which traces back to source rows.

**Thin-source mode (source_mode = THIN):** variance is computed only for lines present in *both* periods being compared. A line that is `not provided` in either period is listed in the table as `not provided`, never narrated, never given a variance. Unit-economics variance is allowed as a thin-source metric: contribution per order, income per order and orders delivered may be compared across periods or against the SME grant budget baseline when both sides are sourced or DER-labelled. A material variance on a DER- line is narrated with its derivation stated, so the reader knows the comparison rests on derived figures.

### 2. Key metrics summary

```
KEY METRICS
                              Current    Prior      Change
Revenue growth (%)                                  X.X%
Gross margin (%)              XX.X%      XX.X%      X.X pp
Operating margin (%)          XX.X%      XX.X%      X.X pp
Net margin (%)                XX.X%      XX.X%      X.X pp
OpEx as % of revenue          XX.X%      XX.X%      X.X pp
Effective tax rate (%)        XX.X%      XX.X%      X.X pp
Contribution per order (Tk)   XX         XX         X
Cash at period end            XX         XX         X
```

(Contribution per order and cash at period end are ShopExample-specific metrics — include them when the entity is ShopExample; drop them for other entities rather than forcing them.)

### 3. Decompose each material variance

Break the total variance into drivers, using only categories the data supports:

- **Volume/quantity effect:** change in volume at prior-period rates (for ShopExample: orders delivered).
- **Rate/price effect:** change in rate/price at current-period volume (for ShopExample: average order value, delivery fee, commission rate).
- **Mix effect:** shift between items with different rates/margins (for ShopExample: fashion vs medicine vs grocery mix; quick vs express delivery mix).
- **New/discontinued items:** present in one period but not the other.
- **One-time/non-recurring items:** not expected to repeat.
- **Timing effect:** items shifting between periods (not a true change in run rate).
- **Currency effect:** FX impact on translated results.

Do not assign a driver you cannot evidence from the source rows. An unexplained driver is written as *unexplained — needs investigation*, never dressed up as a guess.

### 4. Write the narrative — one block per material variance

1. Quantify the variance ($ and %).
2. Say whether it is favourable or unfavourable.
3. Decompose into the drivers above, with amounts where the data supports them.
4. Give the business reason, grounded in the source rows or the user's context — never invented.
5. Say whether it looks temporary or like a trend change, and what evidence supports that call.
6. Note the action required (further investigation, forecast update, process change).

### 5. Material variance summary

| Line item | Variance ($) | Variance (%) | Direction | Preliminary driver | Action |
|-----------|-------------|-------------|-----------|-------------------|--------|
| [Item]    | X           | X.X%        | Unfav.    | [If known]        | Investigate |

## Return contract

Return exactly this, nothing else:

- **variance_path:** path to the variance file.
- **thresholds_used:** the dollar and percent thresholds applied, and the size band they came from.
- **material[]:** each material variance with line item, $ and % variance, direction, driver breakdown, narrative, and action.
- **unexplained[]:** material variances with no evidenced driver, and what would resolve them.
- **metrics:** the key-metrics table.
- **figure_queries[]:** any statement figure that looks wrong (with the line item and why), for the reconcile phase — you do not fix figures yourself.

## Rules

- Never change a statement figure. Report doubts; do not correct them.
- Never narrate a non-material variance. Never invent a driver or a business reason.
- `n/m` when the prior period is zero — never a percent, never "infinite growth".
- A variance against budget uses the budget as it was set — if the SME grant plan and the form disagree on a figure, say which one you used and flag the disagreement; do not silently pick one.
