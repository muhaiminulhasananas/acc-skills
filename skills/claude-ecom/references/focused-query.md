# Focused Query — Claude-Ecom

Adapted from the original's `focused-query.md`. When the user asks a
question about their order data instead of a full review, answer inline —
**do not write a report file.**

## Query → period mapping

| Query pattern | Data source |
| --- | --- |
| last 30 days | 30d trailing window |
| last 3 months / last 90 days | 90d trailing window |
| last year / this year | 365d trailing window |
| last month / a specific month name | full run, extract from `monthly_trend` |
| Q1–Q4 / a specific quarter | full run, extract from `monthly_trend` |

Calendar-month questions ("last month", "January") use the 365d
`monthly_trend`, NOT a 30d trailing window. Use the 30d window only when
the user explicitly asks for "last 30 days".

If the query does not map to a clear period, run the full KPI computation
and answer from the most relevant data.

**Examples:** "how was last month?" → extract from `monthly_trend`;
"how was last year?" → 365d data; "how was Q4 last year?" → extract from
`monthly_trend`; "how's retention looking?" → customer metrics focus
(repeat purchase rate, RFM segments, days to second purchase).

## When 365d coverage is unavailable

Calendar-month and quarter questions need 365d `monthly_trend` data. If
365d coverage is missing (data span under 400 days — see `data_coverage`
in `kpis.json`):

- Answer from the best available trailing window.
- State that the exact calendar-month/quarter breakdown is not available.
- Suggest a full review for deeper analysis.

## Monthly-trend limitation: no year-over-year comparison

`monthly_trend` covers only the most recent 12 months. Comparing "Q4 this
year vs Q4 last year" is not possible. Instead: present absolute values
(revenue, orders) for the requested period, calculate its share of annual
revenue (seasonality concentration), compare against the Q1–Q3 average for
relative scale, and add the 365d overall growth rate as context. Do not
mention the absence of a YoY comparison — omit what cannot be measured.

## Response format

1. **Direct answer** (2–3 sentences with key numbers from `kpis.json`).
2. **Supporting context** (1–2 observations that add nuance — tensions,
   comparisons).
3. **One actionable takeaway** (if the data warrants one).

Total: **10–30 lines.** Headings, KPI tree, and the finding format are NOT
required. Use whatever structure fits the answer best — for example "what's
the new vs returning split?" is clearest as a partial KPI tree.

Apply the same data rules as full reviews: all numbers from `kpis.json`
only, match the user's language (Bengali script when the user asks in
Bengali), and never expose internal check IDs or check counts.
