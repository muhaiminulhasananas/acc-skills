---
name: scope-metrics
description: "Use when starting a build-dashboard run, before any data is fetched: define the dashboard's purpose and audience, and register every metric with its defined source — a metric with no source is dropped, not estimated."
---

# Scope Metrics (Build Dashboard, Phase 1)

Your job: turn the user's dashboard request into a metric registry. You fetch no data and build nothing. You return a plan the orchestrator hands to gather-verify.

## What you receive

The user's dashboard request, as asked, plus any context the orchestrator has (earlier conversation, the user's own records it already checked).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the topic first. The user's own records outrank a web guess — for ShopExample, the known facts (launch zones example-city–Lalmatia–Mohammadpur–Shyamoli–Farmgate/Kolabagan, priority order fashion → medicine → gadget accessories, grocery as a starting category, Tk 49 contribution per order on Tk 71 income) shape which metrics are plausible, but they are NOT data: a metric still needs a live source.
- Note anything already known in your return, so no later phase re-asks it.

### 2. Capture purpose, audience, decision

- **Purpose:** executive overview, operational monitoring, deep-dive analysis, team reporting.
- **Audience:** who will read it (the user alone, a partner, an investor, a team). An investor-facing dashboard gets fewer, rounder numbers and no internal detail; an ops dashboard gets the detail table.
- **Decision:** what the reader will do with it. If no decision follows from a metric, the metric is a candidate for dropping.
- Record all three in one line each and carry them into the registry.

### 3. Ask the clarifying questions (only if needed)

- Ask only when the request is underspecified: no data source named, no timeframe, no audience. Ask at most 3 questions and wait for the answers.
- If the request is already concrete, skip this. Never ask a question the context you were given already answers.
- If the user names a source (a sheet, a CSV, Stripe), record it verbatim — never substitute your own favourite source.

### 4. Build the metric registry — the core deliverable

One row per metric. No metric enters the registry without a defined source.

| Field | Rule |
|---|---|
| metric | Short name, e.g. `total_orders` |
| definition | Exactly what it counts, in one sentence (e.g. "completed orders, excluding cancelled") |
| source | Sheet + tab + range, file + path, connector + query, or "user pasted" — with enough detail that gather-verify can fetch it without asking |
| unit / format | number, Tk currency, %, minutes — and rounding (e.g. Tk to nearest whole, % to 1 decimal) |
| period | The timeframe it covers (e.g. "1–15 Nov 2026") |
| role | KPI card, chart series, or table column |

**Hard caps:** at most 4 KPI cards; at most 3 charts; at most 3 filters. If the user names more, rank by the decision in step 2 and put the rest in a `dropped` list with one line each saying why (usually "no source" or "not a top-4 decision driver"). A metric with no source goes in `dropped` with reason `no defined source` — it is never estimated into existence.

### 5. Define dimensions and filters

- **Dimensions:** what the reader slices by (zone, category, month, channel). At most 3 filters; each filter must be a column that actually exists in the source.
- **Chart plan:** for each chart, name its type and why that type fits (line = time series, bar = category comparison, doughnut = composition <6 categories, stacked bar = composition over time, mixed = volume + rate). A chart without a stated reason is dropped.
- **Filterability — classify every chart:** each chart is either `filterable` (its values come from rows the filters slice, e.g. revenue by zone) or `model-wide` (its values are plan/model constants that no filter can change, e.g. use of funds, demand scenarios). Record the classification in the chart plan. A `model-wide` chart is NOT a failure of the filter rule — but it must be declared here and labelled on the dashboard ("Model-wide — not affected by filters"). Never declare a chart `model-wide` to dodge the filter rule: if its values come from filterable rows, it is `filterable`. At least one chart, or the table + KPIs, must respond to every filter — a dashboard where NO section responds to a filter must not offer that filter at all.

### 6. Pick the effort tier

- **quick** — 1–2 KPIs, one chart, data already in hand: phases 1–4 run in one pass.
- **standard** (default) — 2–4 KPIs, 2–3 charts, a table: all 4 phases, one agent per phase.
- **deep** — board-level or high-stakes: standard + a critic read in phase 4.
- Never plan a deep tier for a quick ask. Never plan a quick tier and call it a verified board report.

## Return contract

Return exactly this, nothing else:

- **purpose / audience / decision:** one line each.
- **metric_registry:** the table from step 4 (all fields, every row).
- **dropped:** each dropped metric + one-line reason.
- **dimensions_and_filters:** dimensions, the ≤3 filters, and the column each filter reads.
- **chart_plan:** each chart + type + one-line reason + filterability (`filterable` / `model-wide`).
- **effort_tier:** quick / standard / deep + one-line reason.
- **open_questions:** anything gather-verify still needs (e.g. "sheet link not provided") — if this list is non-empty, the orchestrator asks the user before phase 2 starts. Never let phase 2 start with an unknown source.
