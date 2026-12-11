---
name: financial-statements
description: "Use when preparing a monthly, quarterly, annual or YTD income statement (P&L), balance sheet or cash-flow statement — closing the books and flagging material variances, comparing actuals to budget, building a financial summary for review, or tracking a startup's income, cash flow and SME grant figures (e.g. ShopExample). Not for tax filing, audited reporting, or forecasting and valuation."
---

# Financial Statements (Muse)

Produce the three statements — income statement, balance sheet, cash-flow statement — from real source data, with period-over-period variance, and prove they tie to each other before anything is delivered.

**This skill does not provide financial advice.** All statements must be reviewed by a qualified financial professional before use in reporting, filings, or a loan/grant submission. Numbers here are bookkeeping and presentation, not advice.

## When to use

- Monthly, quarterly, annual or YTD P&L for a business or project.
- Closing the books and flagging material variances.
- Comparing actuals to prior period, prior year, or budget.
- Building a financial summary for leadership review, an investor, or a SME grant submission.
- Tracking ShopExample's income, costs, cash flow and unit economics over time.

## When NOT to use

- A single quick figure (one revenue number, one margin) — answer directly from the source.
- Tax filing or audited reporting — that needs a qualified professional, not this skill.
- Forecasting or valuation — use the planning/budgeting work that feeds the statements, not this skill.

## The one rule above all others

**Never present a number without its source row.** Every figure in every statement carries a source ID (e.g. `SRC-014`) pointing at a row in the source ledger the gather phase built. A number with no source row is not presented — it is listed as *not provided*. Never fill a gap with a plausible-looking number, never present a zero where data was missing, and never round away a discrepancy.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Gather | `skills/gather/SKILL.md` | Collect source data (trial balance, sheets, receipts, ShopExample records), build the source ledger with one ID per row, normalise periods and currency |
| 2. Build statements | `skills/build-statements/SKILL.md` | Fill the three fixed statement templates from the ledger only; every line item maps to source rows |
| 3. Variance | `skills/variance/SKILL.md` | Dollar / percent / basis-point variance vs prior period, prior year and budget; materiality flags; driver decomposition and narrative |
| 4. Reconcile | `skills/reconcile/SKILL.md` | Tie-out checks (statements must agree with each other), fix or flag every break, assemble the final deliverable |

Four phases only. A fifth agent adds nothing — gathering, building, variance and reconciliation are the whole job.

## Source modes — FULL vs THIN

Not every run has trial-balance detail. The gather phase classifies the source at the end of phase 1, and the mode decides what the run promises:

- **FULL** — the ledger can supply a complete income statement, a balance sheet, and a cash-flow statement that starts from net income. The run promises a tied-out three-statement set: all four tie-outs must PASS.
- **THIN** — the ledger cannot supply one or more of those (e.g. unit-economics figures only, no balance-sheet data, net income uncomputable). The run promises a **prescribed partial statement set** instead: the statements that *can* be built from the ledger, each with its coverage stated, every gap named, and a "what this set can and cannot be used for" block. It never promises the full set, and it never improvises the partial presentation — the thin-source rules in the build-statements and reconcile sub-skills are the prescribed path.

The mode is recorded in the gather return (`source_mode: FULL | THIN`) and printed on every deliverable. A run never switches mode mid-run: if the build phase finds the ledger thinner than the gather phase claimed, it stops and sends the run back to gather for reclassification, it does not quietly drop a statement.

**One statement only.** If the user asks for one statement only (e.g. only the P&L), run gather and build for that statement, run variance on it, and run the reconcile tie-outs that apply to it (tie-out 2 and 4 for a P&L alone still need the balance-sheet figures — if those are not provided, list the tie-outs as not checkable rather than skipping them silently). A one-statement run is a THIN run by definition, with the other two statements named as gaps.

## Inputs — ask once, then work

Before phase 1, pin down (from the user or the context already given):

1. **Entity and currency.** Default for ShopExample work: ShopExample, Tk (BDT). Otherwise the entity and currency the user names.
2. **Period type and period.** `monthly` (e.g. `2026-11`), `quarterly` (`2026-Q4`), `annual` (`2026`), `ytd` (year-to-date). Comparison periods: prior period, prior year same period, and budget if one exists.
3. **Source data.** Where the numbers live: a Google Sheet, a CSV, pasted trial-balance data, ShopExample records in the ShopExample chat, or the SME grant form/plan figures. If no source exists, say so and stop — do not invent data.
4. **Language.** Bengali for the user's exam/study-adjacent work and whenever he asks; English otherwise. Statement line items stay in English (they feed forms and filings); the narrative and variance explanations follow the chosen language.

## Statement templates — fixed line items

The templates live in the build-statements sub-skill. They are fixed: the same line items every period, so periods compare cleanly. Do not add, rename or drop a line item mid-run — if a line item does not apply, show it as `—` (not applicable), never delete it. ShopExample's chart of accounts — how its revenue streams (fashion, medicine, gadget accessories, grocery) and costs (rider payout, shop commission, quick vs express delivery) map onto the templates — lives in `references/shop-example-chart-of-accounts.md`.

## Variance — fixed formulas

- **Dollar variance:** current − prior (or current − budget).
- **Percent variance:** (current − prior) / |prior| × 100. Prior = 0 → report `n/m`, never a percent.
- **Margin change:** basis points (1 bp = 0.01 pp).
- **Favourable / unfavourable** is judged against profit, not against the sign: higher revenue is favourable, higher cost is unfavourable.
- Materiality thresholds are set in the variance sub-skill and scaled to the entity's size. A variance is investigated only when it breaches a threshold — everything else is listed, not narrated.

## Reconciliation — the gate before delivery

No statement set leaves this skill until the reconcile phase has run. What "passing" means depends on the source mode:

- **FULL mode:** all four tie-outs must PASS, or every break is listed as an open item with its amount.
- **THIN mode:** each tie-out is recorded as PASS, FAIL, or **NOT CHECKABLE (thin source)** — a tie-out whose inputs are not provided is NOT CHECKABLE, never a silent skip and never a fake PASS. The deliverable's `ready` is `PARTIAL — THIN SOURCE`, with the missing statements and the open items listed, and the "what this set can and cannot be used for" block from the build phase. A thin-source set is never presented as submittable for a loan/grant filing.

The four tie-outs:

1. **Balance sheet balances:** Total Assets = Total Liabilities + Equity.
2. **Net income ties:** income-statement net income = change in retained earnings (adjusted for owner contributions and withdrawals/dividends).
3. **Cash ties:** cash-flow ending cash = balance-sheet cash and cash equivalents.
4. **Cash flow starts right:** the indirect-method cash-flow statement starts from net income.

A failed tie-out is never hidden by a plug figure. If it cannot be fixed from the source data, it is reported as an open item with the exact difference.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; the brief is the sub-skill file path plus the full task context.
- `muse.memory_search` — check what is already known (ShopExample figures, SME grant numbers, earlier periods) before asking the user again.
- Google Sheets connector — read trial balances and finance sheets the user already keeps; never create or edit a sheet without being asked.
- Google Docs / artifact tools — deliver the statement set as a document when the user asked for a file; otherwise deliver in chat.
- `browser.search` — only for GAAP/IFRS presentation rules when the task genuinely needs them; never for the numbers themselves.
- `muse.exec` with `python3` — recompute every subtotal, variance and tie-out from the ledger; never trust hand-added arithmetic.

## Rules that never bend

- Every number carries a source row ID. No source, no number.
- Missing data is `not provided`, never zero and never a guess.
- Templates are fixed; line items are never renamed or dropped mid-run.
- Currency and period are stated on every statement. Mixed currencies are never added together.
- No plug figures, no hidden adjustments. Every adjustment is a named journal-style entry with its own source row.
- Thin-source runs deliver the prescribed partial set (coverage box + permitted-uses block + NOT CHECKABLE tie-outs), never an improvised partial presentation and never a full set the source cannot support.
- No financial advice. No filing or submission on the user's behalf.
- Approval before any outward action: never email, message or share the statements without the user's explicit go-ahead.
- No passwords or tokens in chat or in skill files, ever.

## Worked example

**ShopExample monthly P&L, November 2026.** Gather pulls the month's order records, rider payouts and shop commissions into the source ledger (one row per order batch, `SRC-001…`). Build-statements fills the income-statement template: revenue split by fashion / medicine / gadget accessories / grocery, cost of revenue (rider payout, shop commission), operating expenses. Variance compares November against October and against the SME grant plan's month-11 figures, flagging that delivery cost per order moved more than the materiality threshold. Reconcile proves net income ties to the change in retained earnings and ending cash ties to the cash balance — then the set is delivered in Bengali narrative with English line items, each figure carrying its source ID.
