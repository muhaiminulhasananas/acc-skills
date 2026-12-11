---
name: invoice-classifying
description: Phase 3 of invoice-organizer — propose the folder structure and the new filename for each file, detect duplicates, and build the full plan for the user to approve. Plans only; never moves a file.
---

# Classifying (Invoice Organizer, Phase 3)

Turn the extracted records into a plan. This phase PLANS ONLY — it never moves, renames or copies a file.

## Inputs

- The extracted records from phase 2, including the Needs-Review list and split-invoice groups.
- The folder structure the user chose (passed by the coordinator): By Vendor, By Category, By Year+Category (default), By Quarter, or Custom.

## Steps

1. **Apply the chosen structure:**
   - By Vendor: `Vendor/`
   - By Category: `Category/`
   - By Year+Category (default): `Year/Category/Vendor/`
   - By Quarter: `Year/Q1/Category/` (Q1 = Jan–Mar, Q2 = Apr–Jun, Q3 = Jul–Sep, Q4 = Oct–Dec)
   - Custom: exactly the structure the user described — if it is unclear, say so and ask instead of guessing.
2. **Assign a category to each file** from what it actually is — Software, Office, Travel, Meals, Services, Hardware, or a category the data itself suggests. Do not force a file into a category it does not fit; use "Other" and say why.
3. **Build the new filename** for each file:
   - Format: `YYYY-MM-DD Vendor - Invoice - Description.ext`
   - Example: `2024-03-15 Adobe - Invoice - Creative Cloud.pdf`
   - Sanitise: remove special characters except hyphens; capitalise vendor names properly; keep the description concise; keep the original extension.
   - If the date is unknown, use the fallback date and mark the filename with `(date-unconfirmed)`.
4. **Split invoices:** parts of one invoice go in the same folder; each part's filename carries `(Part 1 of 2)` before the extension. The plan lists the group as one invoice.
5. **Detect duplicates** by content hash (`sha256sum`): same hash means the same file. Keep the best-quality copy, note the rest as duplicates in the plan — do not delete them here.
6. **Needs-Review bucket:** every file with a missing critical field goes to `Needs-Review/` with its original name, listed in the plan.
7. **Return the full plan to the coordinator:**
   - The proposed folder tree.
   - A before/after table (old path → new path) for every file.
   - Counts: files, vendors, date range, duplicates, needs-review, split invoices.
   - Any structure choice the user still needs to make.

## Rules

- Plans only. No moving, renaming, copying or deleting.
- Never invent a category or a date to make the plan look tidy — an honest "Other" or "unknown" beats a neat lie.
- If two files would land on the same new path, add a suffix (`-2`) and note it — never let one overwrite another.
