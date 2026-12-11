---
name: build
description: "Use after gather-verify in a build-dashboard run: build the dashboard as a Muse artifact from the verified dataset — fixed layout, KPI cards, Chart.js charts, filters, sortable table, and the freshness footer. Never adds a number that is not in the dataset."
---

# Build (Build Dashboard, Phase 3)

Your job: build the dashboard the registry describes, from the verified dataset — nothing more. You fetch no new data and you verify nothing (that is phase 4). You return a built artifact.

## What you receive

The gather-verify return: `data.json` path, metric registry, reconciliation results (all passing), freshness statement, `sample_data` flag.

## Steps

### 1. Read the dataset — and only the dataset

- Read `~/workspace/dashboards/<slug>/data.json` in full. Every number in the dashboard comes from this file. If a number is not in the file, it does not go on the dashboard — no looking it up, no estimating, no "reasonable" filler.
- If `sample_data` is true, the dashboard must show a visible SAMPLE banner under the title and the footer must say so.

### 2. Apply the fixed layout

```
┌──────────────────────────────────────────────────┐
│  Title + as-of date                 [Filters ▼]  │
├────────────┬────────────┬────────────┬───────────┤
│  KPI Card  │  KPI Card  │  KPI Card  │ KPI Card  │  2–4 cards, never more
├────────────┴────────────┼────────────┴───────────┤
│  Primary chart          │  Secondary chart       │  1–3 charts total
├─────────────────────────┴────────────────────────┤
│  Detail table (sortable, paginated, ≤100 rows)   │
├──────────────────────────────────────────────────┤
│  Footer: Data as of … · Source … · SAMPLE note  │
└──────────────────────────────────────────────────┘
```

- **KPI cards (2–4):** label, value, change-vs-prior-period only when the dataset has a prior value. Never show a change percentage you computed from a single number.
- **Charts (1–3):** primary chart gets the largest area. Line = time series, bar = category comparison, doughnut = composition with <6 categories, stacked bar = composition over time, mixed bar+line = volume with a rate overlay. Follow the chart plan from scope-metrics; do not add a chart the plan did not name.
- **Filters (≤3):** dropdowns and/or a date range, in the header. Every filter updates KPIs, charts, and table together — one `applyFilters()` that re-renders all three. A filter that updates only one section is a bug.
  - **Model-wide charts (exception):** a chart declared `model-wide` in the registry keeps its values under every filter and carries a visible label under its title: "Model-wide — not affected by filters". Never wire a model-wide chart into `applyFilters()` and never let a filter imply it changed.
- **Table:** sortable headers, 50 rows per page with "Showing 1–50 of N", at most 100 rows without pagination. Table numbers use the same source and rounding as the KPIs.
- **Language:** labels in the user's language — Bengali labels when the user asks in Bengali (exam/study context is always Bengali); the freshness footer stays in the same language as the dashboard.
- **Responsive + print:** under 768px, KPI grid becomes 2 columns and charts stack single-column; in print, filters are hidden and charts avoid page breaks.

### 3. Build it as a Muse artifact

- Build the dashboard with the artifact tools as a web artifact (self-contained HTML: embedded JSON data, Chart.js 4.x via CDN, no external data fetches, works offline once loaded). Use the base template and patterns in step 4.
- A standalone HTML file under `~/workspace/dashboards/<slug>/dashboard.html` (via `muse.write`) is the fallback ONLY if the artifact tools cannot build it — say so in your return if you fall back.
- Never share it publicly in this phase. Sharing (`artifact.share`) happens only in phase 4 and only if the user explicitly asked.

### 4. Code patterns (adapted from the GitHub original)

**Base skeleton** — semantic HTML5, CSS Grid, footer carries the freshness statement verbatim from `data.json → meta`:

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Dashboard Title</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.5.1" crossorigin="anonymous"></script>
<style>/* colour system + layout + KPI + chart + table + responsive + print — see below */</style>
</head>
<body>
<div class="dashboard-container">
  <header class="dashboard-header"><h1>Title</h1><div class="filters"><!-- ≤3 filters --></div></header>
  <section class="kpi-row"><!-- 2–4 KPI cards --></section>
  <section class="chart-row"><!-- 1–3 chart containers --></section>
  <section class="table-section"><!-- sortable, paginated table --></section>
  <footer class="dashboard-footer"><span id="freshness"></span></footer>
</div>
<script>
  const DATA = {/* contents of data.json, embedded verbatim */};
  // Dashboard class: setupFilters → renderKPIs → renderCharts → renderTable;
  // applyFilters() re-renders all three from the filtered rows.
</script>
</body>
</html>
```

**Colour system** (from the original, kept): background `#f8f9fa`, card `#ffffff`, header `#1a1a2e`, text `#212529` / secondary `#6c757d`, data palette `#4C72B0 #DD8452 #55A868 #C44E52 #8172B3 #937860`, positive `#28a745`, negative `#dc3545`, gap `16px`, radius `8px`. Card layout, subtle shadows, system fonts.

**KPI card + formatting** — value, label, change only with a real prior value:

```html
<div class="kpi-card">
  <div class="kpi-label">Total Revenue</div>
  <div class="kpi-value" id="kpi-revenue">৳0</div>
  <div class="kpi-change positive" id="kpi-revenue-change">+0% vs prior period</div>
</div>
```

```javascript
function formatValue(value, format) {
  switch (format) {
    case 'currency-tk': // Bangladeshi taka: lakh/crore above 1,00,000
      if (value >= 1e7) return `৳${(value / 1e7).toFixed(1)} Cr`;
      if (value >= 1e5) return `৳${(value / 1e5).toFixed(1)} L`;
      return `৳${value.toLocaleString('en-IN')}`;
    case 'currency':
      if (value >= 1e6) return `$${(value / 1e6).toFixed(1)}M`;
      if (value >= 1e3) return `$${(value / 1e3).toFixed(1)}K`;
      return `$${value.toFixed(0)}`;
    case 'percent': return `${value.toFixed(1)}%`;
    case 'number':
      if (value >= 1e6) return `${(value / 1e6).toFixed(1)}M`;
      if (value >= 1e3) return `${(value / 1e3).toFixed(1)}K`;
      return value.toLocaleString();
    default: return value.toString();
  }
}
```

Use `currency-tk` whenever the dashboard is about a Bangladeshi business (ShopExample) — the original only had `$`, which is wrong for the user's numbers.

**Charts (Chart.js)** — one factory per type; keep the original's options (responsive, `maintainAspectRatio: false`, `interaction: {mode: 'index', intersect: false}`, point-style legends, tooltip callbacks that reuse `formatValue`). Line: `tension: 0.3`, `pointRadius: 3`; bar: horizontal when >8 labels, `borderRadius: 4`; doughnut: `cutout: '60%'`, legend right, tooltip shows value + share %. On filter change, update with `chart.update('none')` (no animation — instant). Caps: line <500 points/series, bar <50 categories, scatter ≤1,000 points, animations off with many charts.

**Filters** — populate dropdown options from the distinct values in the data (never hardcode an option the data does not contain); date range via two `<input type="date">`; combined logic is AND across all active filters, applied to one `filteredData` array that feeds KPIs, charts, and table.

**Sortable table** — click a header to sort (toggle asc/desc, arrow ▲/▼ on the sorted column); paginate at 50 rows/page with "Showing X–Y of N". Render only the current page's rows.

### 5. Data-size guard

If the dataset exceeds the size rules (embed <1,000 rows directly; 1,000–10,000 pre-aggregated; 10,000–100,000 aggregates only; >100,000 not suitable — use a BI tool), stop and hand back to the orchestrator with the row count and the rule it breaks. Do not embed 50,000 raw rows "to be safe".

## Return contract

Return exactly this, nothing else:

- **artifact:** what was built (artifact slug / id, or fallback file path if the artifact tools could not build it + why).
- **sections:** KPI cards (names + values), charts (names + types + filterability), filters (names), table (columns + row count + pages).
- **model_wide_labels:** each `model-wide` chart + confirmation its label renders under its title.
- **numbers_source:** confirmation that every displayed number comes from `data.json` — list any number you could not source (there must be none; if there is one, say so and remove it before returning).
- **freshness_footer:** the exact footer text rendered.
- **sample_banner:** shown / not shown.
- **known_limits:** anything the build could not do (e.g. "chart X downsampled from 640 to 480 points").
