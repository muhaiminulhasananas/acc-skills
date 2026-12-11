---
name: gather-verify
description: "Use after scope-metrics in a build-dashboard run: fetch each registered metric from its real source, clean the data, write the dataset and registry to disk, reconcile the numbers, and draft the data-freshness statement. Never invents data."
---

# Gather + Verify (Build Dashboard, Phase 2)

Your job: fetch the data, clean it, and prove the numbers add up — before anything is built. You build no dashboard. You return a verified dataset on disk plus a freshness statement.

## What you receive

The scope-metrics return: purpose, audience, decision, metric registry, dimensions/filters, chart plan, effort tier, open questions (must be empty — if a source is still unknown, stop and hand back to the orchestrator; never guess a source).

## Steps

### 1. Fetch from the real source, metric by metric

- For each registry row, read its stated source: Google Sheets connector (sheet + tab + range), Google Drive (find then read the file), a CSV the user uploaded (`muse.read` it), pasted rows (copy them verbatim into the dataset file), or Stripe connector (only when the registry names Stripe).
- Record for every metric: the exact source location actually read, the date and time it was read (Asia/Dhaka), and the row/cell range the values came from. If a source cannot be read (sheet not found, no access, file missing), mark that metric `unavailable` and stop — do not substitute another source or an estimate without the user explicitly approving the substitution.
- Public web data (`browser.search` / `browser.open`) is allowed ONLY for a benchmark the user explicitly asked to compare against, and it is labelled BENCHMARK with its source and date. It never replaces the user's own numbers.

### 2. Clean — and log every change

- Parse dates into ISO format (`YYYY-MM-DD`); drop rows with no date only if the registry says the metric is date-bound, and log how many were dropped.
- Normalise numbers (strip commas, currency symbols, spaces); log any cell that did not parse and what you did with it.
- Dedupe exact duplicate rows; log the count removed.
- Never silently fill a missing value. A missing value stays missing and is flagged in your return; the build phase shows it as "—" (not zero).
- Write the cleaning log into the dataset file's header comment.

### 3. Write the dataset to disk

Path: `~/workspace/dashboards/<slug>/data.json` (slug from the dashboard title, e.g. `shop-example-metrics`), plus `~/workspace/dashboards/<slug>/metric-registry.md` (the registry, with the actual source location and read time filled in per metric).

Structure the JSON as pre-aggregated chart data, not raw rows, whenever the row count exceeds the dashboard's needs:

```json
{
  "meta": {
    "title": "ShopExample metrics",
    "as_of": "2026-11-16T09:00:00+06:00",
    "as_of_label": "16 Nov 2026, 09:00 Asia/Dhaka",
    "sources": ["Google Sheet 'ShopExample metrics', tab Orders A:D"],
    "sample_data": false,
    "cleaning_log": ["dropped 3 rows with no date", "removed 12 duplicate rows"]
  },
  "kpis": { "total_orders": 1240, "total_revenue_tk": 88000, "avg_delivery_min": 24, "on_time_pct": 91.2 },
  "charts": {
    "daily_orders": [{ "date": "2026-11-01", "orders": 74 }],
    "revenue_by_zone": [{ "zone": "example-city", "revenue_tk": 31000 }],
    "category_share": [{ "category": "fashion", "orders": 512 }]
  },
  "table": [{ "date": "2026-11-01", "zone": "example-city", "orders": 74, "revenue_tk": 5200 }]
}
```

**Sample-data rule:** if the user asked for a template with sample data, set `"sample_data": true`, generate a small realistic dataset matching the registry schema, and flag it in your return in bold. Real and sample data are never mixed in one dataset.

### 4. Reconcile — the numbers must add up

Run every check that applies; a failed check blocks the build phase until it is explained or fixed:

1. **KPI = table total:** each KPI that is a sum or count equals the sum/count of the table rows (within rounding).
2. **KPI = chart total:** each KPI equals the sum of its matching chart series (e.g. total revenue = sum of revenue-by-zone bars).
3. **Percentages sum to 100** (doughnut / share charts), within 0.1 after rounding.
4. **Change vs prior period** (if a KPI shows one): the prior-period value exists in the source and the percentage is recomputed, not copied.
5. **No negative values** where the definition forbids them (orders, revenue, minutes).

Record each check as pass/fail with the two numbers compared. A fail goes in your return with the cause (e.g. "table excludes cancelled orders, KPI includes them — definition mismatch") and the fix applied (e.g. "redefined total_orders as completed only, registry updated").

### 5. Draft the freshness statement

One line, carried verbatim into the dashboard footer by the build phase:

`Data as of <date, time, Asia/Dhaka> · Source: <source name> · <SAMPLE DATA — replace with real data | Next refresh: <how>>`

Example: `Data as of 16 Nov 2026, 09:00 Asia/Dhaka · Source: ShopExample metrics sheet · Refresh by re-running with the updated sheet`.

## Return contract

Return exactly this, nothing else:

- **dataset_path:** `~/workspace/dashboards/<slug>/data.json` (+ registry path).
- **metrics_fetched:** each registry metric + source actually read + read time + row/cell range.
- **unavailable:** any metric that could not be fetched + why (blocks the build unless the user approves dropping it).
- **cleaning_log:** every change made, with counts.
- **reconciliation:** each check + pass/fail + the two numbers compared; fixes applied for any fail.
- **freshness_statement:** the one-line statement from step 5.
- **sample_data:** true/false. If true, bold-flag it.
