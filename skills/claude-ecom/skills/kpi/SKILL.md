---
name: kpi
description: "Use in a claude-ecom review after intake has produced a clean CSV: compute the full KPI set with the script, split it by period, product, and area, and write kpis.json."
---

# KPIs (Claude-Ecom, Phase 2)

Your job: compute the numbers. You diagnose nothing and you recommend nothing. You return a KPI file in which every figure can be traced to a row count and a formula.

## What you receive

The review folder path, `clean.csv` and `intake.json` from phase 1, the currency, and any comparison point the coordinator gave (for ShopExample: Tk 49 contribution per order on Tk 71 income — a comparison point only, never a substitute for the file's own numbers).

## Steps

### 1. Run the script

Run `scripts/compute_kpis.py` on `clean.csv` with `muse.exec`:

```text
python3 ~/.claude/skills/claude-ecom/scripts/compute_kpis.py <review-folder>/clean.csv --out <review-folder>/kpis.json
```

Read `kpis.json` back and confirm it parsed. If the script fails, read its error. A crash on a missing or empty column is a **script bug**, not a data problem: the script's contract is that a missing column yields `null`, never a crash — record the error verbatim and stop the run; do not "fix" the data to work around it, and never invent a column. Only a named input problem the script itself identifies (for example a column the intake map missed) is fixed in the input, and then re-run once. A second failure stops the run — report the error verbatim.

### 2. Verify the script output by hand

Spot-check three figures against the file with `muse.exec` (a shell count/sum over `clean.csv`): total revenue, total orders, and return rate. If a spot check disagrees with `kpis.json` by more than rounding, stop and report both numbers — never overwrite the script output by hand.

### 3. Add the cuts the script does not make

The script already computes the trailing 30d/90d/365d period blocks, the
new-vs-returning KPI tree, the AOV/volume/mix drivers, the monthly trend,
the discount analysis, daily volatility, RFM segments, and the product
analyses — verify each is present in `kpis.json` (a covered period with a
missing block stops the run; an uncovered period is absent, never
invented). From `clean.csv`, compute with `muse.exec` and append to
`kpis.json` only what the script could not:

- **Period split:** the same core KPIs per week (or per month when the file covers 90+ days). A period with fewer than 10 orders is labelled "thin — read with care".
- **Product/category cut:** revenue, orders, and margin/order per category; the top 5 and bottom 5 products by margin.
- **Area cut:** orders, AOV, and delivery cost/order per area (for ShopExample: per cluster — example-city, Gulshan, and the rest — plus quick vs express when the file distinguishes them).
- **Concentration:** share of revenue from the top 10% of customers and from the top 3 products. Over 40% from one product or one customer is recorded here for the diagnostics phase; it is not a verdict on its own.
- **Optional products/inventory file:** when the user supplies one, compute stockout rate (SKUs at zero on hand / all SKUs), overstock (SKUs with 90+ days on hand), and total inventory value. These files are never required.

### 4. Handle missing columns honestly

- No cost column: margin KPIs are `null` with `coverage: 0` and the note "no cost column — margin cannot be computed". Never estimate cost from revenue.
- No delivery-cost column: delivery KPIs are `null` the same way.
- No customer column: repeat rate is `null` the same way.
- A KPI computed on a subset says its coverage: the row count behind it and the share of all rows.

## The KPI set

Full definitions and formulas live in `references/kpi-definitions.md`. The set:

- **Scale:** total revenue, total orders, total items, unique customers, period covered, active days.
- **Basket:** AOV (revenue / orders), items per order, discount share of revenue.
- **Repeat:** repeat rate (customers with 2+ orders / all customers), orders per customer, repeat revenue share.
- **Margin:** gross margin, margin/order, margin rate; contribution/order when delivery cost is known (revenue − product cost − delivery cost, per order).
- **Delivery:** delivery cost/order, delivery cost as a share of AOV, delivery fee collected vs delivery cost paid, net delivery cost/order.
- **Quality:** return rate, refund rate, cancelled rate, each as a share of orders, with the Tk value of returned/refunded orders.
- **Trend:** week-on-week change in orders, revenue, and AOV for the last 4 periods.
- **Trailing windows:** 30d/90d/365d blocks (only where `data_coverage` is true) — summary, prior-period changes, new-vs-returning KPI tree, and AOV/volume/mix drivers; monthly trend with partial-month flags; annualised revenue; `data_quality` warnings.
- **Discount:** average discount rate, discounted order ratio, discount depth trend (increasing / stable / decreasing).
- **Volatility and concentration:** daily revenue CV, largest-order share, top-20% and top-3 product revenue shares.
- **Customer depth:** RFM segments (Champions, Loyal, New Customers, Potential, At Risk, Lost), days to second purchase, average purchase interval.
- **Product depth:** ABC classes, converting SKU rate, multi-item order rate, cross-sell pairs with lift > 2.0, lifecycle stages, price tier count, margin by category with negative-margin categories, free-shipping threshold suggestion (1.2× median AOV) with potential AOV lift.

## Return contract

Return exactly this, nothing else:

- **kpis_file:** path to `kpis.json`, and confirmation the three spot checks passed (with the checked values).
- **headline:** the 6 numbers the report will lead with — revenue, orders, AOV, margin/order (or "not computable — no cost column"), repeat rate (or "not computable"), return rate — each with its coverage.
- **gaps[]:** every KPI that is `null`, with the missing column named.
- **cuts_done:** period / product / area / concentration, each with the row counts behind it.
- **comparison:** each computed KPI next to the comparison point the coordinator gave, when one was given — as a comparison only, never blended into the computed figure.

## Rules

- The script computes; the agent verifies. No KPI enters `kpis.json` from a mental estimate.
- A KPI without a stated coverage is an unusable KPI — record the row count behind every figure.
- Never compare the file's numbers to a benchmark the user did not give. ShopExample's own figures are the only comparison points in play unless the user supplies another.
