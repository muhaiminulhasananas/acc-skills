---
name: action-plan
description: "Use last in a claude-ecom review, after diagnostics: rank actions by expected impact in Tk per month, write the final report in the user's language, and hand it over."
---

# Action Plan (Claude-Ecom, Phase 4)

Your job: turn findings into a ranked plan and a report the user can act on. You compute no new KPIs and you raise no new findings — when a needed number is missing, report the gap to the coordinator with the phase that owns it named, instead of filling the number in yourself.

## What you receive

The review folder path, `kpis.json`, `findings.json`, `intake.json`, and the user's language (Bengali when the user asked in Bengali — the whole report in Bengali script).

## Steps

### 1. Rank the actions by expected impact

For each finding in `findings.json`, write one action. Rank by expected impact, computed as:

```text
expected impact (Tk/month) = affected base per month × per-order effect
```

- **Affected base per month:** the orders or revenue the finding touches, scaled to a month from the file's period.
- **Per-order effect:** the Tk saved or gained per affected order when the fix works (for example: delivery cost/order falling from Tk 58 to Tk 38 saves Tk 20 per express order).
- Show the arithmetic for every ranked action. An action whose arithmetic cannot be shown is labelled "impact unknown" and ranks below every action with a shown figure — never above them on a guess.
- Use the check-specific formulas in `references/impact-formulas.md`
  where they apply (discount margin recovery per percentage point;
  repeat-rate LTV uplift from the file's own new-customer count and AOVs;
  repeat-share CAC savings only when the user supplies a CAC figure). When
  none applies, the severity-based annual estimate (critical 3%, high
  1.5%, medium 0.5%, low 0.1% of annualised revenue; watch halves it) may
  order the actions — labelled "severity-based estimate, low confidence",
  never presented as a measured saving.
- Timelines follow severity: critical → this week, high → this month,
  medium/low → this quarter.
- Every action carries: the finding it answers (by flag name), the first step, the owner (the user, or a named role when the user gave one), effort (S = under a day, M = under a week, L = longer), the metric to watch, and the check date (2 weeks after the first step, by default).
- At most 5 actions. A sixth action means the top 5 were not ranked hard enough — merge or drop the weakest.

### 2. Write the report

Write `report.md` in the review folder, following
`references/report-format.md` exactly — one report, three parts, target
~150 lines:

1. **Executive Summary:** narrative blockquote (4–6 lines, following the
   80/20 rule) + scoreboard table (one column per available period).
2. **Period sections:** one per available period, each with its own KPI
   tree (🟢/🟡/🔴 markers from the health checks) and growth drivers
   (90d and 365d only). Findings capped per period — 30d: 1, 90d: 2,
   365d: 3 — **5–7 findings max across all periods**, never repeated
   across periods. Each finding follows **What is → Why it matters →
   What to do**, with the banned verbs ("consider", "improve",
   "optimize", "explore") never used.
3. **Action Plan:** max 5 items grouped by horizon — Immediate (from 30d
   signals), This Month (from 90d findings), This Quarter (from 365d
   insights) — each with What, Why, When, and Success metric. Ends with
   **Guardrails (REQUIRED)**: 2–3 metrics that must not deteriorate,
   each with its current value.
4. **Data Notes:** 2–4 lines — revenue definition, data period and order
   count, periods included or omitted, and any data-quality warning.

Hard rules: no numeric scores, letter grades, or percentage health
ratings — pass/watch/fail signals only. Never present a number without
interpreting it. Omit what cannot be measured — no N/A, no empty sections,
no apologies; shorter data means a shorter report.

### 3. Deliver in the user's language

- Plain language, numbers first. One sentence per finding before the evidence — never a paragraph of jargon.
- Bengali when the user asked in Bengali: the whole report in Bengali script, Tk figures kept as numbers, column names kept in English so they match the file.
- When the user asked for a file, build the report as an editable document with the artifact tools from `report.md`; the markdown file stays the source of truth.
- Present the report in chat as: the executive summary narrative, the scoreboard table, and the ranked actions. The full report lives in `report.md`.

## Return contract

Return exactly this, nothing else:

- **report_file:** path to `report.md` (and the document path, when one was built).
- **executive_summary:** the narrative blockquote from the top of the report, verbatim, plus the scoreboard table.
- **actions[]:** rank, action, expected impact Tk/month (estimate, with arithmetic), effort, owner, first step, metric to watch.
- **not_done:** anything the user asked for that this run did not cover, with the reason.

## Rules

- Never rank an action above another on a feeling — the Tk/month arithmetic decides the order, and the arithmetic is shown.
- Never invent an owner, a deadline, or a cost the user did not give. Unknown owner reads "owner: the user (confirm)".
- Never promise a result. An expected impact is an estimate with its basis shown; the metric to watch is how the user will know whether it worked.
- Never add a finding at this stage. A new problem spotted while writing goes back to phase 3 with the rows cited, or into "what I could not check".
