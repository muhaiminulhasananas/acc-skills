# Report Format — Claude-Ecom

Adapted from the original's `report-format.md` and `review-narratives.md`.
One report, three parts. **Target ~150 lines.** Tighter is better.

## Part 1: Executive summary

**Narrative (4–6 lines, blockquote):** north-star result and trend across
periods; 1–2 strengths confirmed by data (the 80/20 rule — ~80%
confirmation builds trust, ~20% surprise drives action); the key tension or
risk, with data; the most important action, with its timeline.

**Scoreboard** — one row per KPI, one column per available period:

```text
          30d Pulse     90d Momentum    365d Structure
Revenue   Tk 98K (= flat) Tk 340K (+ 8%)  Tk 1.38M (+ 26%)
Orders    412 (- 3%)    1,280 (+ 5%)    5,784 (+ 10%)
AOV       Tk 238 (= flat) Tk 266 (+ 12%)  Tk 239 (+ 15%)
Customers 287 (- 5%)    812 (+ 3%)      2,765 (+ 10%)
```

`+` improving, `−` deteriorating, `=` stable. Only show periods the data
supports (see data coverage in `kpis.json`).

## Part 2: Period sections

Each period gets its own heading and its own KPI tree. **Never merge
periods into thematic sections**, and **never repeat a finding across
periods** — state it once at the most structural level and reference the
supporting signals from shorter periods.

| Period | Depth | Findings cap | Role |
| --- | --- | --- | --- |
| 30d Pulse | KPI tree + 1–2 sentences | 1 | Flag fires only |
| 90d Momentum | KPI tree + drivers + findings | 2 | Main analytical body |
| 365d Structure | KPI tree + drivers + findings | 3 | Strategic narrative |

**5–7 findings max across all periods.** If only one period is available,
give it the full depth (3 findings).

**KPI tree** (per period, with 🟢/🟡/🔴 markers from
`references/health-checks.md`):

```text
Revenue Tk X (vs prior period: +X%)
|-- 🟢 New Customer Revenue Tk X (X% of total)
|   |-- New Customers: X (+X%)
|   |-- New Customer AOV: Tk X (+X%)
|-- 🟡 Existing Customer Revenue Tk X (X% of total)
    |-- Returning Customers: X (+X%)
    |-- Returning AOV: Tk X (+X%)
    |-- Repeat Purchase Rate: X% (365d only)
```

**Growth drivers** (1–2 sentences, 90d and 365d only): was the change
volume-driven or price-driven? Use the AOV / volume / mix effects from
`kpis.json` — never guess which driver dominated.

**Finding format** — every finding follows **What is → Why it matters →
What to do**:

- **What is:** 1 sentence. Quantitative fact. No interpretation.
- **Why it matters:** data-backed tension — must show contrast
  ("despite", "however", "but"). Abstract concerns ("growth must be
  validated") are prohibited.
- **What to do:** direction and rationale only — 1 sentence. Deadlines and
  success metrics belong in the Action Plan. The verbs "consider",
  "improve", "optimize", "explore" are prohibited — name the concrete move.

**Period interaction rules:** confirm or contradict across periods; if 90d
shows a break, check 30d for continuation; the Executive Summary
synthesises, it does not summarise sequentially.

**Narrative arcs** (pick by trajectory, from the original's
`review-narratives.md`):

- **Strong Growth** (revenue > +10% vs prior period): lead with what is
  compounding, then the one fragility that could stop it.
- **Stable** (−5% to +10%): lead with what is holding, then where the
  flatness is coming from (volume vs AOV vs mix).
- **Declining** (revenue < −5%): lead with the size and the driver of the
  decline, then the earliest fix.
- **Mixed Signals:** name the contradiction explicitly (for example revenue
  up but new customers down) and say which signal is structural.

**Finding templates** (common patterns; adapt, never copy blindly):

- **Growth Dependency:** revenue grows, but only from existing-customer AOV
  while new-customer share is flat — growth stops if frequency slows.
- **Retention Cliff:** repeat rate looks healthy, but the second-to-third
  purchase falloff is steep — a ceiling on lifetime value.
- **Seasonality Dependency:** one quarter holds a large share of annual
  revenue and its share is rising — a shortfall there threatens the year.
- **Product Concentration:** a few SKUs carry most revenue and are ageing
  with no replacements in the pipeline.
- **Revenue Volatility:** daily revenue CV above 0.5 — revenue depends on
  spike days, forecasting is unreliable.
- **Discount Creep:** average discount rate looks fine, but the share of
  discounted orders keeps rising — customers are being trained to wait.
- **Acquisition Stall:** new customer count grows, but new-customer revenue
  share does not — first orders are too small.

**Risk rubric** — a risk is high severity (must appear as a finding) when:
top product > 50% of revenue; returning share < 30%; average discount
> 25% or rising; decline-stage products > 50% of SKUs; revenue AND
customers declining; daily revenue CV > 0.8. Medium risks appear only if
the period's finding cap allows; low risks are omitted.

## Part 3: Action plan (unified, max 5 items)

One list synthesising across all periods, grouped by time horizon:

- **Immediate** (from 30d signals): executable this week, measurable
  within 30 days, stops bleeding or captures a quick win.
- **This Month** (from 90d findings): executable within 30 days, reverses
  a trend or accelerates one, includes a test/learn component.
- **This Quarter** (from 365d insights): structural change, measured over
  3–6 months.

Each item: **What** (one concrete sentence), **Why** (the data reference),
**When** (a specific deadline), **Success metric** (measurable). The Action
Plan is the single source of truth for deadlines and success metrics.

**Guardrails (REQUIRED — omitting them is a format violation):** 2–3
metrics that must not deteriorate while the actions run, each with its
current value — for example "AOV must stay above Tk X (currently Tk Y) |
Repeat purchase rate must not drop below X% | Discount rate must stay
under X%".

## Data notes (2–4 lines)

Always include: revenue definition (net sales after discounts, before tax
and shipping — or the file's own definition when it says otherwise), data
period and order count, periods included or omitted, and any data-quality
warning from `kpis.json` (partial month, short span).

## Hard rules (from the original's Report Contract)

- No numeric scores, letter grades, or percentage health ratings —
  pass/watch/fail signals only.
- Never present numbers without interpretation — always explain why.
- Business language, not jargon; explain terms on first use.
- Connect related findings into systemic patterns (see
  `references/finding-clusters.md`).
- Omit what cannot be measured. No N/A, no empty sections, no apologies.
  Shorter data = shorter report. Gaps are noted in Data Notes only.
- Write the whole report in ONE language — match the user's prompt. For
  the user: Bengali script when he asks in Bengali, Tk figures kept as numbers,
  column names kept in English so they match the file.
