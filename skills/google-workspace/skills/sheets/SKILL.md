---
name: google-workspace-sheets
description: "Use when the task changes a Google spreadsheet's data, formulas or formatting; when the user asks for a new Google Sheet, a new tab, or a tracker built from named numbers and thresholds; and when a Sheet spec must be produced without touching the user's Google account (dry-run mode). Do NOT use to replace a sheet by uploading an .xlsx file (forbidden), or for a downloadable workbook (build a spreadsheet artifact instead)."
---

# Google Sheets — values, formulas, formatting

## Spec first

Before any `create` call, write the spec as a Markdown table: one row per tab with its columns, one row per formula column with the exact formula string, and one row per validation list with its allowed values. The user approves the spec before the live build. In dry-run mode the spec IS the deliverable, plus a local `.xlsx` preview built from it — no `create` call runs.

## Read first

- Structure: `sheets spreadsheets get --params '{"spreadsheetId":"<id>"}'`
- Values: `sheets spreadsheets values get --params '{"spreadsheetId":"<id>","range":"Sheet1!A1:D10"}'` (A1 notation). The `+read` shortcut also reads values.
- Read the structure or cell contents before writing. IDs are opaque — use only IDs from earlier commands or the user.

## Write values

- Create: `sheets spreadsheets create --json '{"properties":{"title":"<title>"}}'`
- Append: `sheets spreadsheets values append --params '{"spreadsheetId":"<id>","range":"Sheet1!A:D","valueInputOption":"USER_ENTERED"}' --json '{"values":[["a","b"]]}'`; `+append --spreadsheet <id> --values 'a,b,c'` adds one row to the first visible tab.
- Update a specific range with `values update`.
- `valueInputOption`: `USER_ENTERED` when Sheets should parse dates, currency and formulas; `RAW` when those strings are data. `+append` always parses — use `values append`/`update` for `RAW`.

## Structure and formatting

- One `sheets spreadsheets batchUpdate` call: `addSheet` for a new tab, `repeatCell` with `userEnteredFormat` for header styles and number formats, `updateSheetProperties` to freeze the header row, `updateDimensionProperties` for column widths.
- A new spreadsheet can carry formats in its `create` body instead.
- Keep the spreadsheet ID, tab IDs and unaffected ranges intact.

## Formula portability — rules learned from real defects

- Never use an array formula. Use a helper column with one formula per row instead (for example a per-row `MEDIAN` helper column, not one array `MEDIAN` over the range).
- Use ASCII operators only inside `COUNTIFS` / `SUMIFS` criteria strings. Never write Unicode `≤` / `≥` in a criteria string: a band label that says `≤25 min` will not match a criteria string that says `<=25`, and the gate silently counts zero. Keep the label text and the criteria text character-identical.
- Use commas as argument separators in every formula. Never use semicolons.
- Shade formula columns with a fill colour so nobody overwrites a formula with a typed value.
- Freeze the header row and add a filter to every data tab.

## Dry-run build (no account writes)

1. **Write the spec** — tabs, columns, validation lists, formulas (see Spec first).
2. **Build the local `.xlsx`** — build it from the spec with openpyxl: one tab per spec tab, frozen headers, filters, dropdown validation lists, formula columns shaded.
3. **Pre-fill from named sources only** — copy schedule and source rows verbatim from the source files. Never invent shop names, addresses, routes or numbers.
4. **Hand off for offline verification** — the verification sub-skill reopens the file and checks values AND formulas (§4). Never upload the `.xlsx` over a Google Sheet.

## Rules

- NEVER upload an `.xlsx` over a Google Sheet — Google replaces the whole file, discarding every other tab and every edit the user made. Change one part with `values update` or `batchUpdate`; give the user a downloadable workbook by building a spreadsheet artifact instead.
- Confirm before editing a shared spreadsheet — its contents change for other people.
- After the edit, hand off to the verification sub-skill: it reads values AND formulas back (with a field mask, since `spreadsheets get` returns no cell data by default) before anything is reported ready.

## Return contract

Return `spreadsheetId`, the tab names created or changed, the exact ranges written, the formulas added (as strings), and the source files every pre-filled row came from. In dry-run mode return the spec path, the local `.xlsx` path, and the label `SPEC + LOCAL PREVIEW ONLY — live Google Sheet not created`.
