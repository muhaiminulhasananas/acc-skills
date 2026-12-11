---
name: build-dashboard
description: "Build an interactive dashboard from a dataset — business metrics become a shareable view in one step. Use when the user wants an executive overview with KPI cards, a team monitoring snapshot, query or spreadsheet results turned into a shareable dashboard, or several charts with filters in one view. Delivers a verified artifact dashboard where every number traces to its source. Do NOT use for a single chart (use a quick chart instead), a live real-time operations board (use a BI tool), or a one-off number (answer directly)."
---

# Build Dashboard (Muse)

Turn a dataset into one shareable interactive dashboard — KPI cards, charts, filters, detail table — built as a Muse artifact, with a freshness statement and a verification gate: **every number on the dashboard must trace to its source, or it does not ship.**

The spine is Anthropic's `build-dashboard` skill from `anthropics/knowledge-work-plugins` (read in full from GitHub, 2026-11-16: `data/skills/build-dashboard/SKILL.md`, 924 lines — base HTML template, KPI card pattern, Chart.js line/bar/doughnut patterns, filter and sortable-table logic, CSS system, data-size rules). This version keeps that spine and fixes what it lacks: the original is one flat file with no phases, no metric discipline, and it happily invents "realistic sample data" — so a dashboard could show invented numbers as if they were real. This version adds a metric registry (no metric without a defined source), a data-freshness statement, a verification gate with reconciliation checks, Muse-native delivery (artifact, not a loose HTML file the user must open themselves), and a worked ShopExample example from the user's real work.

No performance number is claimed for this skill. It is built to be stronger by method — fewer ways to show a wrong number — not by a measured multiple.

## When to use

- The user asks for a dashboard, an executive overview, KPI cards, a monitoring snapshot, or "turn this data into a view I can share".
- The data exists somewhere real: a Google Sheet, a CSV, pasted rows, or a connector (Google Sheets, Stripe) the agent can read.
- Several metrics belong together in one view with filters.

## When NOT to use

- One chart only — build the chart directly, no dashboard machinery.
- A live real-time board (stock ticker, live ops) — these dashboards are point-in-time snapshots; say so and point at a BI tool instead.
- The user only wants a number answered — answer it directly.
- No data and no defined source for the metrics — scope first; never invent data and present it as real.

## The four rules that never bend

1. **No metric without a source.** Every KPI, chart series, and table column is registered with its source (sheet + tab + range, file + path, connector + query, or "user pasted"). A metric with no source is dropped, not estimated.
2. **Sample data is labelled, never silent.** If the user asks for a template with sample data, every value is clearly marked SAMPLE in the dashboard itself, and the return says how to swap in real data. Real and sample data are never mixed in one view.
3. **Every number traces to its source.** The verification gate checks each displayed number against its source row or cell. A number that cannot be traced is removed before delivery.
4. **Freshness is stated on the dashboard.** As-of date, source, and refresh note appear in the footer of every dashboard. A dashboard without an as-of date does not ship.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files and claims on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scope metrics | `skills/scope-metrics/SKILL.md` | Purpose, audience, metric registry (each metric + its defined source), dimensions/filters, layout choice, effort tier |
| 2. Gather + verify | `skills/gather-verify/SKILL.md` | Fetch data from its real source, clean it, write the metric registry + dataset to disk, reconcile (KPIs sum to table totals), draft the freshness statement |
| 3. Build | `skills/build/SKILL.md` | Layout rules, KPI cards, Chart.js charts, filters, sortable table, freshness footer — built as a Muse artifact (standalone HTML file in `~/workspace/` only as a fallback) |
| 4. Verify + deliver | `skills/verify-deliver/SKILL.md` | Traceability audit (every number → source), render check, freshness statement present, deliver the artifact, record update instructions |

## Layout rules (fixed — the original's layout, tightened)

```
┌──────────────────────────────────────────────────┐
│  Title + as-of date                 [Filters ▼]  │
├────────────┬────────────┬────────────┬───────────┤
│  KPI Card  │  KPI Card  │  KPI Card  │ KPI Card  │  2–4 cards, never more
├────────────┴────────────┼────────────┴───────────┤
│  Primary chart          │  Secondary chart       │  1–3 charts total
│  (largest area)         │                        │
├─────────────────────────┴────────────────────────┤
│  Detail table (sortable, paginated, ≤100 rows)   │
├──────────────────────────────────────────────────┤
│  Footer: Data as of … · Source … · SAMPLE note  │
└──────────────────────────────────────────────────┘
```

- **KPI cards: 2–4, never more.** If the user names 5+ headline numbers, scope-metrics picks the top 4; the rest become chart series or table columns.
- **Charts: 1–3.** Primary chart gets the largest area. Line = time series, bar = category comparison, doughnut = composition with <6 categories, stacked bar = composition over time, mixed bar+line = volume with a rate overlay.
- **Filters: at most 3** (dropdowns and/or a date range). Every filter must update KPIs, charts, and table together. A filter that updates only one section is a bug.
  - **Exception — model-wide charts:** a chart whose values are plan/model constants (e.g. use of funds, demand scenarios) cannot change with a filter. Such a chart is declared `model-wide` in the registry (scope-metrics step 5), carries a visible label on the dashboard — "Model-wide — not affected by filters" — and is exempt from the update rule. Everything filterable (table rows, KPIs computed from them, filterable charts) must still update together; a filter that updates only the table while a filterable KPI stays frozen is still a bug. A model-wide chart must never be presented as if it responds to a filter.
- **Table: sortable, paginated at 50 rows per page**, at most 100 rows visible without pagination. Table columns show the same numbers as the KPIs — same source, same rounding.
- **Responsive + print-friendly** (2-column KPI grid and single-column charts under 768px; filters hidden in print).

## Data-size rules (from the original, kept)

| Rows | Approach |
|---|---|
| <1,000 | Embed directly in the artifact. Full interactivity. |
| 1,000–10,000 | Embed, but pre-aggregate for charts. |
| 10,000–100,000 | Pre-aggregate before embedding; embed aggregates only. |
| >100,000 | Not suitable for a client-side dashboard. Use a BI tool or paginate. Say so. |

Chart caps: line charts <500 points per series (downsample), bar charts <50 categories, scatter plots cap 1,000 points, animations off when many charts are present, `Chart.update('none')` on filter change.

## Effort tiers — scale to the ask

| Tier | When | What ships |
|---|---|---|
| quick | 1–2 KPIs, one chart, data already in hand | Phases 1–4 in one pass, no subagent fan-out; still the registry + freshness + traceability check |
| standard | The default: 2–4 KPIs, 2–3 charts, a table | All 4 phases, one agent per phase |
| deep | Board-level, high-stakes, or the user asked for exhaustive coverage | Standard + a critic read in phase 4 (a second agent re-traces 5 numbers at random) |

Never run a deep tier on a quick ask. Never present a quick tier as a verified board report.

## Worked example — ShopExample metrics dashboard

User: "Build a ShopExample dashboard: orders, revenue, delivery time, top zones."

- **Scope-metrics** registers 4 KPIs, each with a source: total orders (Google Sheet `ShopExample metrics`, tab `Orders`, col A:D), total revenue Tk (same sheet, `Orders` revenue col), avg delivery minutes (tab `Deliveries`), on-time % (tab `Deliveries`, delivered ≤ promised). Dimensions: zone (example-city, Lalmatia, Mohammadpur, Shyamoli, Farmgate/Kolabagan), category (fashion, medicine, gadget accessories, grocery). Filters: zone + date range. Charts: daily orders line, revenue by zone bar, category share doughnut.
- **Gather-verify** reads the sheet via the Google Sheets connector, writes the dataset to `~/workspace/dashboards/shop-example-metrics/`, reconciles: KPI total orders = sum of table rows = sum of the line chart; revenue KPI = sum of zone bars. Freshness: "Data as of 16 Nov 2026, 09:00 Asia/Dhaka · Source: ShopExample metrics sheet".
- **Build** creates the artifact with the layout above; Tk formatting (`৳` prefix, lakh/crore abbreviation above 1,00,000), Bengali labels if the user asks for Bengali delivery.
- **Verify-deliver** traces each of the 4 KPIs, 3 chart totals, and 5 sampled table rows back to sheet cells, renders the artifact, delivers it with the freshness line and "refresh by re-running with the updated sheet" instructions.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase (phase 1–4 sequential).
- Artifact tools — build the dashboard as a shareable web artifact; `artifact.share` only when the user explicitly asks for a public link (sharing makes it public to anyone — say so first).
- `muse.write` / `muse.read` — dataset, metric registry, and (fallback only) a standalone HTML file under `~/workspace/dashboards/<slug>/`.
- Google Sheets connector — read live metric data; Google Drive connector — find the source sheet/file. Stripe connector — revenue metrics when the user names Stripe as the source. `browser.search` / `browser.open` — only for public benchmark data the user explicitly asks to compare against, never as a substitute for the user's own numbers.
- `muse.memory_search` — check what is already known (e.g. ShopExample's zones, launch phases, Tk 49 contribution per order on Tk 71 income) before asking the user.

## Rules that never bend (again, because they are the point)

- Never invent a number and show it as real. Estimates are labelled ESTIMATE with their basis; sample data is labelled SAMPLE on the dashboard itself.
- Never present a dashboard as current unless the source was read for it. The as-of date is the date the source was read, not the date the dashboard was built.
- Never share a dashboard publicly without the user explicitly asking — `artifact.share` only on an explicit ask.
- Never send the dashboard, or any data in it, to anyone by email or message without explicit approval — delivery is the artifact card in chat.
- No passwords or tokens in chat or in skill files, ever. No apps connected, no GitHub writes.
