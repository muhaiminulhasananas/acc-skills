---
name: invoice-tax-summary
description: Phase 5 of invoice-organizer — build the CSV summary, totals by category, vendor and month, and the completion report for the accountant. Amounts as extracted, never converted.
---

# Tax Summary (Invoice Organizer, Phase 5)

Build the summary the accountant needs, from the filed records.

## Inputs

- The filed records (new paths + extracted fields) from phases 2–4.
- The Needs-Review list, the duplicates list, and the split-invoice groups.

## Steps

1. **Build the CSV** at `<organised-folder>/invoice-summary.csv` with columns:
   `Date,Vendor,Invoice Number,Description,Amount,Currency,Category,File Path`
   One row per filed invoice, in date order. Split-invoice parts get `(Part N of M)` in the Description, and the completion summary reports each split group as one invoice.
2. **Totals, per currency separately** (never add Tk and $ together):
   - Total by category.
   - Total by vendor.
   - Total by month.
   - Total by quarter, if the user wants it.
   - Grand total per currency, with the file count.
3. **Optional reconciliation:** if the user gave a reference to check against — a bank statement, an expected total, or a reimbursement figure — compare it with the filed totals (per currency) and report what matches and what does not. Do not force the figures to match; report the gap plainly.
4. **If the user wants a spreadsheet**, build an `.xlsx` with the documents skill from the same data (the CSV stays the source of truth).
5. **Return the completion summary to the coordinator:**
   - Files processed, date range, vendors count.
   - Totals by category (per currency).
   - Split invoices (each group as one invoice, with its parts).
   - Files in Needs-Review (with why each one is there).
   - Duplicates found (and which copy was kept).
   - Reconciliation result, if one was run.
   - The CSV path, and the `.xlsx` path if one was built.
   - Next steps: review the CSV, check Needs-Review, hand the CSV to the accountant.

## Rules

- Amounts exactly as extracted. Never convert currencies, never round, never mix currencies in a total.
- Every figure traces to a filed invoice. If a figure cannot be traced, leave it out and say so.
- This skill files documents. It does not give tax advice and does not decide what is deductible — the summary labels categories, the accountant decides.
- Deliver the summary in the language the user is writing in.
