---
name: invoice-extracting
description: Phase 2 of invoice-organizer — read each invoice file and extract date, vendor, invoice number, amount, description and payment method. Never invent a missing field.
---

# Extracting (Invoice Organizer, Phase 2)

Read each file from the collecting phase and extract its structured fields.

## Inputs

- The file list from phase 1, including the split-part groups.
- The coordinator's instruction if the user only wants certain fields.

## Steps

1. **Read each file with `muse.read`.** It extracts text from PDFs and reads receipt images. For a PDF that returns no text (a scan), say so and flag the file for review instead of guessing.
2. **Extract these fields per file:**
   - Date — normalised to `YYYY-MM-DD`. Invoices print dates many ways (`15 Mar 2024`, `03/15/2024`, `15/03/2024`, `2024-03-15`). When day/month order is ambiguous (e.g. `03/04/2024`), prefer the format the vendor uses elsewhere on the document; if it stays ambiguous, keep the printed form and mark confidence low.
   - Vendor / company name (usually at the top).
   - Invoice number (look for "Invoice #", "Invoice No.", "Receipt No.").
   - Amount — the GRAND TOTAL (look for "Total", "Amount Due", "Grand Total") — not the subtotal and not the VAT line. If several totals appear, pick the largest labelled total and note the ambiguity. Copy it exactly as printed, WITH its currency as printed (Tk, ৳, $, €, £ — never convert, never drop the symbol, never assume `$` means USD).
   - Description — product or service, concise.
   - Payment method, if shown (card, bKash, bank transfer, cash, COD).
   - Tax / VAT, if shown.
3. **Split invoices:** files flagged as parts of one invoice (same vendor + invoice number + date) are extracted once as a SINGLE record, with the part files listed. If the parts disagree (different amounts, different dates), note it and send the group to Needs-Review.
4. **Resolve conflicts:** if the filename and the content disagree, the content wins — note the conflict.
5. **Fallbacks, in order:** the document content, then the filename, then the file's modified date. A fallback is always labelled as a fallback, never presented as certain.
6. **Return to the coordinator:** one record per file (path, date, vendor, invoice number, amount, currency, description, payment method, confidence per field), one record per split-invoice group, plus a Needs-Review list for files where a critical field (date, vendor or amount) could not be found.

## Rules

- Never invent a date, vendor or amount. Unknown stays "unknown".
- Amounts are copied exactly. Never convert currencies, never round, never drop decimals.
- Do not move, rename or delete any file in this phase.
- If a file is unreadable, corrupted or not an invoice at all, say so and move on — do not force it into the records.
