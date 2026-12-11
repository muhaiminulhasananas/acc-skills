---
name: reconcile
description: "Use last, after variance: run the four tie-out checks proving the statements agree with each other, fix or flag every break, and assemble the final statement set for delivery."
---

# Reconcile (Financial Statements, Phase 4)

Your job: prove the statement set is internally consistent, fix what can be fixed from the source data, flag what cannot, and assemble the deliverable. Nothing leaves this skill until this phase has run.

## What you receive

The gather return (ledger path, open items), the build return (statements path, mapping, adjustments) and the variance return (variance path, figure queries). Read all three files in full.

## The four tie-outs — all must pass or be listed as open

Recompute each with `python3` via `muse.exec` from the ledger and the statements. Hand-checked tie-outs are not trusted.

### Thin-source mode (source_mode = THIN)

A tie-out whose inputs are `not provided` is recorded as **NOT CHECKABLE (thin source)** — a third status alongside PASS and FAIL. It is never a silent skip and never a fake PASS. The tie-out table gains the reason: which input is missing and which gap in the coverage box it maps to. A thin-source run's `ready` is **PARTIAL — THIN SOURCE**, never YES, and the deliverable carries the build phase's permitted-uses block verbatim. The gate still does its job in thin mode: any tie-out that *can* be checked (e.g. cash flow starting from net income when net income exists) must PASS or be listed as an open item with its exact difference.

### 1. Balance sheet balances

**Total Assets = Total Liabilities + Equity.** Difference must be exactly zero. If not, the difference is a break: trace it to a ledger row, a mis-mapped line item, or a missing row — in that order.

### 2. Net income ties to retained earnings

**Net income (income statement) = change in retained earnings** between the prior and current balance sheets, adjusted for owner contributions and withdrawals/dividends in the period:

```
Ending retained earnings = Beginning retained earnings
                         + Net income
                         + Owner contributions
                         − Owner withdrawals / dividends
```

Any difference is a break. Common causes: a contribution recorded as revenue, a withdrawal recorded as an expense, or a prior-period retained-earnings figure taken from the wrong statement.

### 3. Cash ties

**Cash-flow ending cash = balance-sheet cash and cash equivalents.** Also: **beginning cash = prior period's ending cash.** A difference is a break — trace it through the cash-flow statement's operating/investing/financing sections.

### 4. Cash flow starts from net income

The indirect-method cash-flow statement's first line is the net income this run computed. If it starts from any other figure, that is a break.

## Steps

### 1. Run the tie-outs

Produce a tie-out table in `~/workspace/finance/<entity>-<period>/reconciliation.md`:

| Check | Expected | Actual | Difference | Status |
|-------|----------|--------|-----------|--------|
| BS balances | 0 | X | X | PASS / FAIL |
| Net income → retained earnings | 0 | X | X | PASS / FAIL |
| Ending cash | 0 | X | X | PASS / FAIL |
| Cash flow starts from net income | net income | X | X | PASS / FAIL |

### 2. Fix or flag every break

- **Fixable from source data** (mis-mapped row, arithmetic slip, duplicate row): fix it in the ledger or the mapping, re-run the script, and record the fix with the row IDs involved. Never fix by editing a statement total directly.
- **Not fixable** (missing data, contradictory sources): leave the figures as they are and record the break as an **open item** with the exact difference, the line items involved, and what would resolve it.
- **Never use a plug figure.** No "balancing item", no rounding adjustment hidden in a line, no silent reclassification. If a break cannot be fixed, it is reported — that is the honest output.

### 3. Clear the gather phase's open items

Work through the duplicates, mixed-currency rows, undated rows and contradictions the gather phase listed. For each: resolved (with how) or carried forward as an open item.

### 4. Assemble the final deliverable

Append to the statements file (or produce `~/workspace/finance/<entity>-<period>/statement-set.md`):

1. The three statements, with source IDs beside every line item.
2. The key-metrics summary from the variance phase.
3. The material-variance summary table.
4. The tie-out table and the open-items list.
5. Notes: currency, period, units, what is `not provided`, and the disclaimer that the statements are not financial advice and need review by a qualified professional before reporting, filing or submission.

Deliver in the user's chosen language for narrative (Bengali when the user asks or for ShopExample work he reads in Bengali); statement line items stay in English. If the user asked for a file, deliver as a Google Doc or artifact — and only send/share it with the user's explicit go-ahead.

## Return contract

Return exactly this, nothing else:

- **deliverable_path:** path to the final statement set.
- **tie_outs:** the four checks with expected, actual, difference and PASS/FAIL.
- **fixes[]:** each fix applied, with row IDs and what changed.
- **open_items[]:** each unresolved break or gap, with the exact amount, the line items involved, and what would resolve it.
- **ready:** YES (all four tie-outs pass and no open item blocks use) or PARTIAL — THIN SOURCE (thin-source run: tie-outs recorded as PASS / FAIL / NOT CHECKABLE, missing statements named, permitted-uses block attached) or NO WITH OPEN ITEMS (list which ones) — never YES when a break is still open or a statement is missing.

## Rules

- No plug figures, ever. A break that cannot be fixed is reported, not hidden.
- In thin-source mode a tie-out is NOT CHECKABLE only when an input is genuinely `not provided`; a checkable tie-out that fails is FAIL, never NOT CHECKABLE.
- Never edit a statement total directly — fix the ledger row or the mapping, then recompute.
- Never deliver a statement set that has not passed through this phase.
- If `ready` is NO WITH OPEN ITEMS, say plainly what the statements can and cannot be used for until the items are resolved.
