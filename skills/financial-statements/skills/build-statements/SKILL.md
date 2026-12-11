---
name: build-statements
description: "Use after the gather phase, once the source ledger exists: fill the three fixed statement templates (income statement, balance sheet, cash-flow statement) from ledger rows only, with every line item citing its source IDs."
---

# Build Statements (Financial Statements, Phase 2)

Your job: turn the source ledger into the three statements. You compute no variances and run no tie-outs — but you build so the later phases can: every line item cites its source rows, and every subtotal is recomputed by script.

## What you receive

The gather phase's return: entity, currency, period, ledger path, totals by account, missing list. Read the ledger file in full before writing a single figure.

## The templates — fixed line items

The line items below are fixed. Use them every period so periods compare cleanly. A line item that does not apply shows `—` (not applicable). A line item with no source data shows `not provided`. Never rename, drop or add a line item mid-run.

### Income statement (ASC 220 / IAS 1)

```
INCOME STATEMENT — <Entity>
Period: <period description> | Currency: <currency> | (in <units>, unless otherwise noted)

REVENUE
  Product revenue                    [source IDs]
  Service revenue                    [source IDs]
  Other revenue                      [source IDs]
TOTAL REVENUE
COST OF REVENUE
  Cost of goods / services sold      [source IDs]
GROSS PROFIT
  Gross margin %
OPERATING EXPENSES
  Research & development             [source IDs]
  Sales & marketing                  [source IDs]
  General & administrative           [source IDs]
TOTAL OPERATING EXPENSES
OPERATING INCOME (LOSS)
  Operating margin %
OTHER INCOME (EXPENSE)
  Interest income                    [source IDs]
  Interest expense                   [source IDs]
  Other, net                         [source IDs]
TOTAL OTHER INCOME (EXPENSE)
INCOME BEFORE TAXES
  Income tax expense                 [source IDs]
NET INCOME (LOSS)
  Net margin %
```

For ShopExample, map the revenue and cost lines via `references/shop-example-chart-of-accounts.md` (fashion / medicine / gadget accessories / grocery under product revenue; rider payout and shop commission under cost of revenue; quick vs express delivery fees split out as their own revenue lines when the data supports it).

### Balance sheet (ASC 210 / IAS 1)

```
BALANCE SHEET — <Entity>
As at: <period-end date> | Currency: <currency>

ASSETS
Current assets
  Cash and cash equivalents
  Short-term investments
  Accounts receivable, net
  Inventory
  Prepaid expenses and other current assets
Total current assets
Non-current assets
  Property and equipment, net
  Operating lease right-of-use assets
  Goodwill
  Intangible assets, net
  Long-term investments
  Other non-current assets
Total non-current assets
TOTAL ASSETS

LIABILITIES AND EQUITY
Current liabilities
  Accounts payable
  Accrued liabilities
  Deferred revenue, current portion
  Current portion of long-term debt
  Operating lease liabilities, current portion
  Other current liabilities
Total current liabilities
Non-current liabilities
  Long-term debt
  Deferred revenue, non-current
  Operating lease liabilities, non-current
  Other non-current liabilities
Total non-current liabilities
Total liabilities
Equity
  Owner's capital / common stock
  Additional paid-in capital
  Retained earnings (accumulated deficit)
  Accumulated other comprehensive income (loss)
  Treasury stock
Total equity
TOTAL LIABILITIES AND EQUITY
```

Presentation rules: current vs non-current split at 12 months (or the operating cycle if longer); assets in order of liquidity; receivables net of allowance for credit losses; property and equipment net of accumulated depreciation; goodwill not amortised (impairment-tested).

### Cash-flow statement — indirect method (ASC 230 / IAS 7)

```
CASH FLOW STATEMENT — <Entity>
Period: <period description> | Currency: <currency>

CASH FLOWS FROM OPERATING ACTIVITIES
Net income (loss)                                   [from income statement]
Adjustments to reconcile net income to net cash:
  Depreciation and amortisation
  Stock-based compensation
  Deferred income taxes
  Loss (gain) on disposal of assets
  Impairment charges
  Other non-cash items
Changes in operating assets and liabilities:
  Accounts receivable
  Inventory
  Prepaid expenses and other assets
  Accounts payable
  Accrued liabilities
  Deferred revenue
  Other liabilities
Net cash provided by (used in) operating activities

CASH FLOWS FROM INVESTING ACTIVITIES
  Purchases of property and equipment
  Purchases / proceeds of investments
  Acquisitions, net of cash acquired
  Other investing activities
Net cash provided by (used in) investing activities

CASH FLOWS FROM FINANCING ACTIVITIES
  Proceeds from / repayment of debt
  Proceeds from issuance of stock / owner contributions
  Repurchases of stock / owner withdrawals
  Dividends paid
Net cash provided by (used in) financing activities

Effect of exchange rate changes on cash
Net increase (decrease) in cash and cash equivalents
Cash and cash equivalents, beginning of period
Cash and cash equivalents, end of period
```

The indirect method is the default. It must start from the net income this phase computed — never from a different period's figure. Interest paid and income taxes paid are disclosed in the notes.

## Steps

### 1. Map ledger rows to line items

- For each ledger row, assign exactly one statement line item. A row feeding two lines is split into two ledger rows first (go back to the gather ledger — do not split silently here).
- Keep the mapping table in your working file: `line item → source IDs`. This table is the audit trail.

### 2. Fill the templates

- Write the three statements to `~/workspace/finance/<entity>-<period>/statements.md`, in the templates above, with the source IDs beside every line item.
- Every figure is a sum of its cited ledger rows — nothing else.

### 3. Recompute everything by script

- Run `python3` via `muse.exec` over the ledger: recompute every subtotal, total, margin and the cash-flow roll-forward. Hand-added arithmetic is not trusted.
- If the script's total disagrees with a hand-entered figure, the script wins and the figure is corrected — and the correction is noted in your return.

### 4. Handle the missing list

- For each item on the gather phase's missing list, the line shows `not provided` and the notes section records what is missing and where it might be found. Never plug it with zero or a prior-period figure.

## Thin-source mode (source_mode = THIN)

When the gather phase classified the run THIN, follow this prescribed path instead of improvising around the templates above:

1. **Build only what the ledger supports.** A statement is built only if at least one of its lines has a source row. A statement with no source row at all is omitted as a whole and named in the coverage box — it is not printed as a page of `not provided` lines.
2. **Partial income statement.** Fill the template lines that have source rows; every other line shows `not provided`. If operating expenses have no source breakdown, gross profit and operating income are `not provided` too — a subtotal is never computed from a partial set of inputs. Lines built from DER- rows are labelled "derived — see ledger".
3. **Partial cash-flow statement.** Only the sections with sourced figures are printed (e.g. an operating-cash-flow total sourced from the model). The indirect method still starts from net income — if net income is `not provided`, the cash-flow statement states that it cannot start from net income and prints the sourced total as a standalone figure, never as a reconciled statement.
4. **Coverage & gaps box (mandatory, at the top of the statements file).** State, in a fixed block:
   - `SOURCE MODE: THIN` and why (which of income detail / balance-sheet data / computable net income are missing).
   - Which statements are present, which are partial, which are omitted entirely.
   - Every gap: the missing statement or line, and where the data might be found.
   - Every contradiction the ledger surfaced, with its open-item ID.
5. **Permitted-uses block (mandatory).** State plainly what the partial set can be used for (e.g. checking unit economics, spotting contradictions in the source, preparing questions for the bank) and what it cannot be used for (e.g. a SME grant loan/grant submission, an investor report, any filing). A thin-source set is never presented as submittable.
6. **No invention, no completion.** Thin-source mode changes the presentation, never the rule: a number still needs a source row, a gap is still `not provided`, and no plug figure is ever used to make a partial statement look complete.

## Period-end adjustments (apply only when the source data supports them)

1. **Accruals:** expenses incurred but not yet paid (payables, payroll, interest).
2. **Deferrals:** prepaid expenses, deferred revenue and deferred costs for the period.
3. **Depreciation and amortisation:** from the fixed-asset and intangible schedules.
4. **Bad-debt provision:** allowance for credit losses from the receivables aging.
5. **Inventory adjustments:** write-downs for obsolete, slow-moving or impaired inventory.
6. **FX revaluation:** foreign-currency monetary items at period-end rates.
7. **Tax provision:** current and deferred income tax expense.
8. **Fair-value adjustments:** mark-to-market items.

Each adjustment is a named journal-style entry added to the ledger as its own row (with its basis stated), never a silent edit to an existing row.

## Return contract

Return exactly this, nothing else:

- **statements_path:** path to the statements file.
- **mapping:** line item → source IDs (the full table, or its file path if long).
- **script_check:** the recomputation script's output — every subtotal verified, or the list of corrections made.
- **not_provided[]:** line items shown as `not provided`, with the missing item behind each.
- **source_mode:** `FULL` or `THIN` as received from gather; if the ledger proved thinner than classified, the run was returned to gather — record that here.
- **coverage:** (THIN only) which statements are present / partial / omitted, and the permitted-uses block as written in the statements file.
- **adjustments[]:** each adjustment applied, with its ledger row ID and basis.
- **notes:** anything the variance or reconcile phase must know (e.g. a line item whose source rows were partial).

## Rules

- Ledger rows only. A figure with no ledger row behind it does not go in a statement.
- Never invent a line item, never rename one, never drop one.
- Never present a number without its source IDs beside it.
- No plug figures. If a total does not come out of its rows, say so — the reconcile phase owns the fix.
