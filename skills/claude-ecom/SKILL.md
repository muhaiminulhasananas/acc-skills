---
name: claude-ecom
description: "Use when the user hands over an e-commerce orders or sales CSV and wants a full business review or sales analysis — key KPIs, what is wrong, and what to do next — or asks to review my orders, review my sales, analyse ShopExample order data, find why profit is low, rank fixes by impact, or asks a focused question about their order data like how was last month or how is retention. Delivers plain-language findings with numbers, every claim tied to a row and column. Do NOT use for a single quick fact about one order, for building a store, or for marketing copy."
---

# Claude-Ecom (Muse)

Turn an orders CSV into a business review the user can act on: the KPIs, the diagnosis, and the action plan — every number computed from the file, every finding tied to evidence.

## When to use

- The user uploads or points to an orders / sales CSV and asks for a review, analysis, or "what is going on with my shop".
- The user asks about ShopExample order data: revenue, profit per order, delivery cost, repeat customers, returns.
- The user asks why profit is low, which products or areas lose money, or what to fix first.
- The user asks a focused question about their order data ("how was last month?", "how's retention?", "why did revenue drop?") — that is Focused Query mode, not a full review.

## Mode selection

| Arguments / intent | Mode | Output |
| --- | --- | --- |
| empty or `review` | Full Review (auto-selects periods from data coverage) | `report.md` |
| `review 30d` / `90d` / `365d` | Full Review, single period | `report.md` for that period |
| contains a natural-language question | Focused Query | Inline answer (10–30 lines), no file |

## When NOT to use

- A single quick fact about one order — read the file directly.
- Building or changing a store, a website, or a marketing campaign — that is another skill's work.
- No data file exists and the user has not offered one — ask for the CSV first; never invent orders.

## The shared data model

One folder per review, under the task folder: `<task-folder>/ecom-review/`

| file | what |
| --- | --- |
| `intake.json` | the CSV as received: path, rows, columns, column map (with Tier 2 fuzzy mappings flagged), data-quality verdict, what was excluded and why, data span and data coverage |
| `clean.csv` | the working copy after intake: one row per order line, normalised column names, bad rows removed to `excluded.csv` with a reason each |
| `excluded.csv` | every dropped row, with its original row number and the reason it was dropped |
| `kpis.json` | every KPI in `references/kpi-definitions.md`, computed by `scripts/compute_kpis.py`, with the period and the row counts behind each one — including the trailing 30d/90d/365d period blocks, the new-vs-returning KPI tree, the AOV/volume/mix drivers, the monthly trend, the discount analysis, RFM segments, and the product analyses |
| `findings.json` | health-check verdicts (pass/watch/fail), anomaly flags, activated finding clusters, and diagnostics, each with row/column citations and the numbers behind it |
| `report.md` | the final review, built from `kpis.json` + `findings.json` per `references/report-format.md` (executive summary + scoreboard, per-period KPI trees, action plan with guardrails), in the user's language |

## The pipeline — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Intake | `skills/intake/SKILL.md` | CSV intake checks: columns (two-tier mapping, Shopify detection), dates, duplicates, bad values, column map, clean working copy |
| 2. KPIs | `skills/kpi/SKILL.md` | Compute the full KPI set with the script; trailing windows, KPI tree, drivers, discount/RFM/product cuts |
| 3. Diagnostics | `skills/diagnostics/SKILL.md` | 23 health checks pass/watch/fail, 12 anomaly flags, finding clusters, diagnostics tied to row/column evidence |
| 4. Action plan | `skills/action-plan/SKILL.md` | Actions ranked by expected impact in Tk/month, with owner, first step, and metric to watch; the final report |
| 5. Focused query (alternative to 3–4) | `skills/focused-query/SKILL.md` | Answer one question inline in 10–30 lines from `kpis.json`; writes no file |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + the review folder path + full task context (subagents don't inherit context). Phases run in order — KPIs need the clean file, diagnostics need the KPIs, the action plan needs the diagnostics. A focused query runs phases 1–2 only, then phase 5. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## First steps (coordinator)

1. Get the CSV: ask for the file if none was supplied. Note the period it covers and the currency (Tk is the default for the user's Bangladesh work; use the currency the file uses when it says otherwise).
2. Create `<task-folder>/ecom-review/` and dispatch phase 1 with the CSV path.
3. After each phase, read the file that phase was required to write (`intake.json`, then `kpis.json`, then `findings.json`) before dispatching the next phase. A missing file stops the run — say what is missing, never proceed on a verbal summary.
4. If the user asked for one phase only (KPIs only, or the action plan only), run that phase only — and say plainly which inputs are missing and fill them first. If the user asked a focused question, run phases 1–2, then phase 5 (focused query) — no report file.

## Worked example — ShopExample

the user hands over four months of ShopExample orders. Intake maps `order_id, date, customer_id, area, category, items, order_value, delivery_fee, delivery_cost, status` and drops 3 duplicate order IDs. KPIs show AOV Tk 420, margin/order Tk 49 on Tk 71 income per order (the user's own SME grant figures, used here as the comparison point — never as a substitute for the file's own numbers), delivery cost Tk 38/order, repeat rate 18%, return rate 4%. The trailing 30d block shows revenue down 7% vs the prior 30d, driven by volume (orders down 6%) rather than AOV, and the KPI tree shows returning-customer revenue carrying 82% of the total. Diagnostics flag delivery cost at 9% of AOV in the example-city cluster but 31% of AOV on express orders beyond 5 km, with row citations. The action plan ranks first: cap express-zone delivery cost — estimated Tk 18,000/month recovered — ahead of a repeat-customer offer. The report is delivered in Bengali because the user asked in Bengali.

## Worked example — focused query

the user asks "how was last month?" Intake and KPIs run as above. The
focused-query phase reads `monthly_trend` (not the 30d trailing window)
and answers inline in ~15 lines: revenue Tk 72,620 on 81 orders in
October, AOV Tk 897, up from Tk 54,040 on 70 orders in September; the
growth came from returning customers, so the one takeaway is a
first-order offer, not more discounting. No file is written. (Figures
from the skill's own script test on a 120-day sample file.)

## Rules that never bend

- **Missing columns yield null, never a crash.** `scripts/compute_kpis.py` is None-safe by contract: a KPI whose column is missing — or present but with no usable values — is `null` with a note naming the column, and the run continues. A script crash on a missing column is a skill bug to fix in the script, never a reason to blame or "repair" the data.
- **Every number is computed from the file.** A KPI that was not computed by the script or by a shown calculation does not appear in the report. Never invent an order, a customer, or a benchmark. Numbers come from `kpis.json` only — never from an outside source (Shopify Analytics, Google Analytics, or memory of another file). Recommending an outside investigation as an action is allowed; quoting numbers from one is not.
- **Report contract.** The report follows `references/report-format.md`: executive summary + scoreboard, one KPI tree per available period, 5–7 findings max (30d: 1, 90d: 2, 365d: 3), never the same finding twice, action plan of at most 5 items grouped by horizon and ending with Guardrails. No numeric scores, letter grades, or percentage health ratings — pass/watch/fail signals only. Never expose internal check IDs or check counts in the report.
- **Every finding cites evidence.** A diagnostic names the file, the column, and the row numbers or the row count behind it. A finding with no citation goes in "could not verify", never in the findings.
- **Estimates are labelled estimates.** An expected-impact figure says "estimate" and shows its basis: affected base × per-order effect. A guess without a basis is not ranked.
- **ShopExample figures are comparison points, never data.** Tk 49 contribution per order on Tk 71 income, quick vs express tiers, the 4–5 km radius, and the fashion → medicine → gadget-accessories priority come from the user's own records. They explain what a number means for ShopExample; they never replace the CSV's own numbers.
- **Plain language with numbers.** Lead with the number, then one sentence saying what it means, then the evidence. No jargon without a short explanation.
- **Bengali when asked in Bengali.** When the user asks in Bengali, the whole report is in Bengali script, with Tk figures and the same citations.
- **No outward action.** This skill reads a file and writes a review. It never emails, messages, posts, or changes a store, and it never sends the CSV anywhere. Approval is needed before any of those steps, and they are outside this skill.
- **Customer data stays in the workspace.** Order files can hold names, phone numbers, and addresses. Never paste customer details into chat, a search query, or any outside service. Report aggregates; cite row numbers, never customer identities.
- **Stop conditions.** Stop and report instead of guessing when: no CSV is supplied, the file has no order value or date column, fewer than 30 usable orders remain after intake, or the period is unclear and the user cannot clarify. Say exactly what is missing.
