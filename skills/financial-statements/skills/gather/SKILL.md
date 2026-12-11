---
name: gather
description: "Use at the start of a financial-statements run, before any statement is built: collect source data, pin down entity, currency and periods, and build the source ledger with one ID per row that every later number must cite."
---

# Gather (Financial Statements, Phase 1)

Your job: collect the raw numbers and turn them into a source ledger. You build no statements and compute no variances. You return a ledger the build phase can trust — and a list of what is missing.

## What you receive

Entity, currency, period type and period, and where the numbers live (sheet, CSV, pasted data, ShopExample records, SME grant figures) — from the orchestrator's brief. If any of these is missing, ask the orchestrator (via your return) rather than guessing.

## Steps

### 1. Check what is already known

- Run `muse.memory_search` for the entity's earlier periods and figures (for ShopExample: prior months' income, cash flow, SME grant plan figures such as contribution per order). The user's own records outrank a web guess.
- If a prior period's statement set exists in the workspace, read it: its line items and source ledger are the comparison baseline. Note the file path in your return.

### 2. Pull the source data

- **Google Sheet:** use the Google Sheets connector to read the named sheet/tab. Read the header row and confirm which columns are amounts, dates and accounts before taking any number.
- **CSV / file in the workspace:** read it with `muse.read`; confirm delimiter, header row and currency column.
- **Pasted trial balance / figures:** take them verbatim from the brief; never retype a number from memory.
- **ShopExample records:** order records, rider payouts, shop commissions, delivery fees — from the ShopExample chat context or files the orchestrator names. Map each record to the chart of accounts in `references/shop-example-chart-of-accounts.md`.
- **No source exists:** stop and say so in your return. Do not invent data, do not estimate, do not proceed to building.

### 3. Normalise periods and currency

- Record the exact period boundaries (e.g. monthly `2026-11` = 1–30 November 2026) and the comparison periods (prior period, prior year same period, budget if one exists).
- One currency per run. If source rows mix currencies (e.g. Tk and USD), convert at a stated rate with the rate and its source recorded — or flag the row as unconvertible and exclude it from totals, listed as an open item. Never add mixed currencies together.
- Normalise dates to ISO (`YYYY-MM-DD`). A row with no usable date is flagged, not silently assigned to the period.

### 4. Build the source ledger

Write `~/workspace/finance/<entity>-<period>/source-ledger.md` (create the directory if needed) with one row per source figure:

| ID | Date | Account / line | Description | Amount | Currency | Source |
|----|------|----------------|-------------|--------|----------|--------|
| SRC-001 | 2026-11-03 | Revenue — fashion | Order batch, example-city | 12,400 | Tk | ShopExample order records, Nov |

Rules for the ledger:

- **One ID per row, sequential, never reused.** Every later number cites one or more of these IDs.
- **Amounts are as-sourced.** No netting, no rounding beyond the source's own precision. A negative is written with a minus sign, never hidden in brackets alone.
- **Adjustments are rows too.** An accrual, deferral or reclassification is its own ledger row with a description saying what it adjusts and why — never a silent edit to another row.
- **Duplicates are flagged, not deleted.** If the same figure appears twice from two sources, keep both rows and mark them as a possible duplicate for the reconcile phase.

### 5. List what is missing

- Every figure the statements will need that has no source row goes in the **missing list**: what it is, which statement line it feeds, and where it might be found.
- Missing is `not provided`. It is never zero, never an estimate, never filled from a prior period.

### 6. Classify the source mode — FULL vs THIN

Decide the mode from the ledger, not from a guess about what "should" exist:

- **FULL** only when the ledger can supply all three: (a) an income statement with revenue and cost detail down to operating income, (b) at least one balance-sheet figure per section (assets, liabilities, equity) with a period-end cash figure, and (c) a net income that can be computed from (a). If any one of the three is missing, the mode is THIN.
- **THIN** when the source is unit economics, summary totals, a loan-application form, or any partial record — e.g. per-order income/contribution figures with annual totals but no balance-sheet data and no operating-expense breakdown. Record exactly which of (a)/(b)/(c) are missing and why.
- Unit-economics rows are legitimate source rows: a per-order figure (e.g. Tk 71 income/order, Tk 49 contribution/order) is one ledger row per component with its stated basis, and a derived annual total from it is a DER- row (see step 4 rules on derived rows below) — never presented as if it were a sourced total.
- **Derived rows (DER-).** A figure computed from sourced rows (e.g. annual orders = annual income ÷ income per order) gets its own row ID `DER-xxx` in a separate derived section of the ledger, with the formula and the input row IDs written beside it. A DER- row is never cited as a source row, and a statement line built from DER- rows is labelled "derived — see ledger" so no reader mistakes it for sourced data.
- The mode is final for this run: if the build phase finds the ledger thinner than classified, the run returns to gather for reclassification — it does not quietly drop a statement.

## Return contract

Return exactly this, nothing else:

- **entity:** name and currency.
- **period:** period type, period, exact date boundaries; comparison periods.
- **ledger_path:** path to the source ledger file.
- **row_count:** number of ledger rows.
- **source_mode:** `FULL` or `THIN`, with which of (a) income-statement detail, (b) balance-sheet data, (c) computable net income are missing and why.
- **derived_count:** number of DER- rows, each with its formula and input row IDs.
- **total_by_account:** the summed amount per account/line from the ledger (recomputed, not hand-added — use `python3` via `muse.exec` to sum).
- **missing[]:** each with `item`, `statement_line`, `where_to_find`.
- **open_items[]:** duplicates, mixed-currency rows, undated rows, anything the reconcile phase must look at.
- **already_known:** earlier-period figures found in memory or workspace, with file paths.

## Rules

- No statements, no variances, no conclusions — that is the next phases' job.
- Never present a number without recording its source in the ledger.
- Never convert currency without recording the rate and its source.
- If the source data contradicts itself (two sources, two different figures for the same item), record both and flag it — do not pick one silently.
