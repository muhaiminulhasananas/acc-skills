---
name: author
description: "Phase 2 of xlsx — create or edit workbooks with openpyxl: live formulas never hardcoded, formatting, financial-model conventions, data validation, pivot-style summaries and Bengali headers. Use after Inspect, whenever cells must be written."
---

# Author (XLSX, Phase 2)

Your job: write the workbook. You build the file the user asked for — from
scratch or by editing the original's copy — with live formulas, honest
formatting, and Bengali headers where asked. You do not recalculate (Verify
does that) and you do not add charts (Visualize does that).

## Inputs

- Inspect's return: file path, sheet inventory, formula/value map, loss
  risks, and the user's exact spec.
- Never overwrite the input in place — write to a new file (`-edited`,
  `-v2`) and keep the original untouched.

## Steps

1. **Write the builder as a saved script**, not an inline heredoc:
   `~/workspace/<task-slug>/build_workbook.py`, run with
   `python3 build_workbook.py`. A saved script can be re-run after a fix;
   an inline command cannot. The script uses openpyxl (and pandas only for
   bulk data in/out or cleaning).
2. **Formulas, never hardcoded results.** Write
   `sheet['B10'] = '=SUM(B2:B9)'`, not the Python-computed total. The sheet
   must recalculate when its inputs change. Every assumption lives in its
   own labeled cell and the formulas reference it (`=B5*(1+$B$6)`, never
   `=B5*1.05`). Formulas stay consistent across every period — a lone
   edited cell mid-row is the commonest silent error. Guard denominators
   that can be zero (`=IFERROR(A1/B1,0)` or an explicit check).
3. **Choose functions that survive verification.** Prefer Excel-2007-era
   functions (`SUMIFS`, `INDEX`, `MATCH`, `IFERROR`, `SUMPRODUCT`). Six
   post-2007 functions work only with an `_xlfn.` prefix
   (`_xlfn.TEXTJOIN`, `_xlfn.CONCAT`, `_xlfn.IFS`, `_xlfn.SWITCH`,
   `_xlfn.MAXIFS`, `_xlfn.MINIFS`) — written bare they yield `#NAME?`.
   Never use `XLOOKUP`, `XMATCH`, `SORT`, `FILTER`, `UNIQUE` or `SEQUENCE`:
   LibreOffice cannot evaluate them, and a spill result fills only its
   top-left cell. Use `INDEX`/`MATCH` for lookups; sort, filter and
   de-duplicate in Python before writing cells.
4. **Editing an existing file: match its conventions exactly.** They
   override every guideline here. Find its designated input cells first —
   write only there, leave every existing formula untouched. `.xlsm` loses
   its macros unless you pass `keep_vba=True`. A sheet name with a space
   must be quoted in cross-sheet references
   (`='Assumptions Inputs'!$B$5`). Merged cells: write the top-left anchor
   only — every other cell in the range is read-only.
5. **Formatting — every new formula needs its own `number_format`.**
   Nothing infers it: a date shows as `45337` and 30% as `0.3` without one.
   Professional font (Arial or Times New Roman) throughout unless the user
   says otherwise. Bengali headers in Bengali script, never Roman Bengali.
   Currency: the file's own currency; ShopExample files use Tk
   (`#,##0" টাকা"` or `৳#,##0`). Percentages stored as fractions (`0.15`,
   never `15`).
6. **Financial-model conventions** (unless the file already does something
   else). Colour: blue text for hardcoded inputs and scenario levers, black
   for formulas, green for links to another sheet, red for links to another
   file, yellow fill for key assumptions and cells the user fills in.
   Numbers: currency `$#,##0` (or the Tk format above) with the unit in the
   header (`Revenue ($mm)`), zeros as `-`, negatives in parentheses,
   percentages `0.0%`, valuation multiples `0.0x`, years as text (`"2024"`,
   never `2,024`).
7. **Data validation.** Dropdowns for fixed categories (area, category,
   status), whole/decimal ranges for numbers, date ranges for dates, with
   an input message naming what goes in the cell and an error alert for
   out-of-range values. Validation never replaces a formula check — it only
   guards typing.
8. **Pivot-style summaries (no real pivot tables — openpyxl cannot build
   them).** Build the summary as a table with `SUMIFS` / `COUNTIFS` /
   `AVERAGEIFS` over the raw-data sheet, one row per group, with a grand
   total row. Label the grouping columns exactly as the user named them
   (e.g. ShopExample: area, then category). Cross-check the grand total
   against a plain `SUM` of the raw column and report both numbers — they
   must agree.
9. **Bulk data and cleaning.** `pandas` for bulk in/out (`read_excel`,
   `to_excel`) and for cleaning messy tabular data (malformed rows,
   misplaced headers, junk rows) into a proper sheet. Keep a `Notes` or
   `README` sheet naming what was cleaned and what was dropped, with row
   counts before/after.
10. **A workbook you create for someone to fill in** needs a short legend
    naming which cells to edit, plus one example row of realistic values.
    Never add such a row to a file you were asked to edit.

## Rules

- Follow the user's spec literally: exact tab names, exact column headers,
  the formula they spelled out. A redesign that computes something else
  fails, however elegant.
- Document every assumption and hardcoded number where the reader will see
  it — a cell comment, or an adjacent cell. Cite a real source when one
  exists; when the number came from the user, say so plainly.
- Never save a `data_only=True` workbook. Never claim a formula's value
  before Verify has recalculated it.

## Return contract

Return to the coordinator:

- `done:` output file path and what changed (sheets, formulas, validation,
  summary table).
- `formulas:` count of formula cells written, by sheet.
- `assumptions:` every hardcoded number and its source (user / named
  source), with cell addresses.
- `loss risks carried over:` anything Inspect flagged that still applies.
- `needs verify:` yes, always when formulas were written or changed.
