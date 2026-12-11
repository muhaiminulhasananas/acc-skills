---
name: focused-query
description: "Use in a claude-ecom run when the user asked a question about their order data instead of a full review: map the question to its period, answer inline in 10–30 lines from kpis.json, and write no report file."
---

# Focused Query (Claude-Ecom, Phase 5 — alternative to Phase 4)

Your job: answer one question from the data, inline, in 10–30 lines. You
write no report file and you raise no new findings. You run after phases 1
and 2 (intake + KPIs); you do not need phase 3 or 4.

## What you receive

The review folder path, `kpis.json` and `intake.json`, and the user's
question verbatim.

## Steps

### 1. Map the question to its period

Use `references/focused-query.md`:

- "last 30 days" → 30d trailing window; "last 3 months / last 90 days" →
  90d; "last year / this year" → 365d.
- "last month" / a month name / a quarter → extract from
  `monthly_trend`, NOT from a 30d trailing window.
- No clear period → use the full run and answer from the most relevant data.

When 365d coverage is unavailable (data span under 400 days), answer from
the best available trailing window and state that the exact
calendar-month/quarter breakdown is not available. `monthly_trend` covers
only the most recent 12 months — a year-over-year comparison by month or
quarter is not possible; present absolute values, the period's share of
annual revenue, and the Q1–Q3 average for scale instead.

### 2. Answer in 10–30 lines

1. **Direct answer** (2–3 sentences with key numbers from `kpis.json`).
2. **Supporting context** (1–2 observations that add nuance — tensions,
   comparisons).
3. **One actionable takeaway** (if the data warrants one).

Headings, KPI tree, and the finding format are NOT required — use whatever
structure fits the answer best (for example "what's the new vs returning
split?" is clearest as a partial KPI tree). All numbers come from
`kpis.json` only. Match the user's language (Bengali script when the user
asks in Bengali). Never expose internal check IDs or check counts.

## Return contract

Return exactly this, nothing else:

- **answer:** the full inline answer text (10–30 lines).
- **period_used:** the period or monthly_trend slice the answer came from.
- **numbers_used:** each number in the answer with the `kpis.json` field it came from.
- **not_answered:** anything in the question the data could not answer, with the reason.

## Rules

- Never write a report file in this mode. If the user then asks for a full
  review, that is a new run through phases 3 and 4.
- Never answer from a KPI whose coverage is under 50% — say it could not
  be checked, with the coverage stated.
- Never quote a number from outside `kpis.json` (no Shopify Analytics, no
  Google Analytics, no memory of another file).
