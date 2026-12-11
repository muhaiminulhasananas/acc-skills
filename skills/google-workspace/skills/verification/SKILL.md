---
name: google-workspace-verification
description: "Use when a Google Docs, Sheets, Slides or Drive change must be checked before the user is told the work is done; after EVERY edit, upload or share in Google Workspace; and when a dry-run spec or local preview must be verified offline because no live file exists. Do NOT use as a substitute for making the change itself, and never call work ready on the basis of a successful API call alone."
---

# Verification — read it back, then check with fresh eyes

## 1. Read the live file back

A successful write proves the API accepted the request, not that the file reads correctly. Read the result back before calling it ready.

- Docs: `documents get` — check the text and that the styling landed.
- Sheets: `spreadsheets get` with ranges and a field mask (it returns no cell data by default) — check values AND formulas. Example mask: `sheets(properties(title,gridProperties(frozenRowCount)),data(rowData(values(formattedValue,effectiveFormat(backgroundColor,numberFormat,textFormat)))))`.
- Slides: `presentations get` — confirm the page count matches the artifact. Tell the user the slides are images, so their text cannot be edited in Google Slides.
- Drive: `files get` with `webViewLink` — confirm the name, location and sharing state.

## 2. Fresh-eyes check

Read the result as if you have never seen the task: would a reader understand it, is anything ambiguous, contradictory or missing, does every number and name match what was asked for? If you find a gap, say exactly what it is and send it back to the app agent or drafting agent — do not silently fix it and do not call the work ready.

## 3. Report

- Report by the file's name and the `webViewLink` Drive returns (fetch that field when needed). Never construct a Drive URL.
- Keep IDs, revision IDs and raw JSON out of replies unless the user asks or a failure needs troubleshooting.
- Deliver in the language the user is writing in.
- If verification fails, report what is wrong and what happens next — never claim a change is ready on the basis of a successful API call alone.

## 4. Offline / dry-run verification (no live file exists)

When the deliverable is a spec plus a local `.xlsx` preview, verify it offline — the live read-back in §1 cannot run, so these checks replace it. Never report the dry-run as a finished Google file.

1. **Reopen the file** — open the local `.xlsx` with fresh eyes and read every tab.
2. **Check values AND formulas** — confirm every pre-filled row matches its source file field by field, and read every formula string cell by cell.
3. **Evaluate the formulas in Python** — openpyxl does not compute formulas, and no spreadsheet engine is installed here, so evaluate each key formula independently in Python and compare the result with the value the formula must produce.
4. **Check operator and label mismatches** — search every criteria string for Unicode `≤` / `≥` and confirm each one matches its band label character for character. Confirm no array formula survived — every array formula must have a helper-column replacement.
5. **Check the spec against the file** — confirm every spec tab exists, every spec column exists in order, and every spec formula is present as written.
6. **Flag threshold contradictions** — when a source design's thresholds contradict themselves at the bare-pass point (for example a count that passes but a floor that fails on the same numbers), flag it in writing. Never silently patch the source thresholds.
7. **Record the live status** — write `live: unproven — no live Google Sheet was created or read back` in the report, and list the exact live check still needed: open the file once in Sheets, confirm the Summary state, enter one test row and check the counts move, then delete the test row.

## Return contract

Return `file name`, `webViewLink` (live mode) or the spec path and local file path (dry-run mode), what was read back, each check passed or failed, and `live: verified` or `live: unproven`. A report without the `live:` field is incomplete.
