---
name: document-formats-xlsx
description: Phase 2 of document-formats — advanced spreadsheet work: formulas that recalculate, charts, data validation, financial-model conventions, and fixing or cleaning existing .xlsx/.xlsm/.csv files. Simple reads and fresh tables route to the built-in documents skill instead.
---

# XLSX (Document Formats, Phase 2)

`openpyxl` and `pandas` are installed — they are the primary tools. LibreOffice recalculates; openpyxl alone never does.

## Inputs

- The file path (`.xlsx`, `.xlsm`, `.xltx`, `.csv`, `.tsv`), and the task: create, edit, fix, chart, or clean.
- Never overwrite the input in place — write to a new file and keep the original.

## Steps

1. **Read the model twice.** `load_workbook(data_only=True)` gives cached values with the formulas gone; the default load gives formula strings with no values. One pass cannot give you both — read formulas and values in two passes and keep them side by side. Never save a `data_only=True` workbook: it has no formulas left, and saving replaces every one with a literal, permanently.
2. **Formulas, never hardcoded results.** Write `sheet['B10'] = '=SUM(B2:B9)'`, not the Python-computed total. The sheet must recalculate when its inputs change. Every assumption lives in its own labeled cell and the formulas reference it (`=B5*(1+$B$6)`, never `=B5*1.05`). Formulas stay consistent across every period — a lone edited cell mid-row is the commonest silent error. Guard denominators that can be zero.
3. **Choose functions that survive verification.** Prefer Excel-2007-era functions (`SUMIFS`, `INDEX`, `MATCH`, `IFERROR`, `SUMPRODUCT`). Six post-2007 functions work only with an `_xlfn.` prefix (`_xlfn.TEXTJOIN`, `_xlfn.CONCAT`, `_xlfn.IFS`, `_xlfn.SWITCH`, `_xlfn.MAXIFS`, `_xlfn.MINIFS`) — written bare they yield `#NAME?`. Never use `XLOOKUP`, `XMATCH`, `SORT`, `FILTER`, `UNIQUE` or `SEQUENCE`: LibreOffice cannot evaluate them, and a spill result fills only its top-left cell. Use `INDEX`/`MATCH` for lookups; sort, filter and de-duplicate in Python before writing cells.
4. **Recalculate — mandatory whenever the file contains formulas.** openpyxl writes formulas as strings with no cached values, so until recalculation every formula cell reads back as `None`. Recalculate on a copy with LibreOffice, read the values back, and report the result: total formulas, total errors, and every error cell. **Zero formula errors before delivery** — fix what is named and run it again. A clean recalc proves the formulas *evaluate*, not that they are *right*: write 2–3 formulas first and check they pull the values you expect before building out a grid. Formulas LibreOffice cannot evaluate (`_xlfn.XLOOKUP`, links to another workbook) keep their old values — say so plainly instead of claiming they are verified.
5. **Charts.** Build with openpyxl. On every new chart set `chart.roundedCorners = False`, `.overlay = False` on the legend and on each title, and (except pie/doughnut) `chart.x_axis.delete = False` and `chart.y_axis.delete = False` — or Excel may draw the title or legend over the plot, round the frame, or draw no axes. With a `DateAxis`, set `chart.y_axis.crossAx = 500`.
6. **Financial-model conventions** (unless the file already does something else). Colour: blue text for hardcoded inputs and scenario levers, black for formulas, green for links to another sheet, red for links to another file, yellow fill for key assumptions and cells the user fills in. Numbers: currency `$#,##0` with the unit in the header (`Revenue ($mm)`), zeros as `-`, negatives in parentheses, percentages `0.0%` stored as fractions (`0.15`, never `15`), valuation multiples `0.0x`, years as text (`"2024"`, never `2,024`).
7. **Editing an existing file: match its conventions exactly.** Find its designated input cells first — a distinct font colour, fill or shading marks them — write only there, and leave every existing formula untouched. `.xlsm` loses its macros unless you pass `keep_vba=True`. A sheet name with a space must be quoted in cross-sheet references (`='Assumptions Inputs'!$B$5`). Saving an upload drops text boxes, shapes and slicers — check `xl/drawings/` and `xl/slicers/` first and tell the user if any exist. Every new formula needs its own `number_format` (date, %, currency) — nothing infers it.
8. **Bulk data and cleaning.** `pandas` for bulk in/out (`read_excel`, `to_excel`) and for cleaning messy tabular data (malformed rows, misplaced headers, junk rows) into a proper sheet. Merged cells: write the top-left anchor only — every other cell in the range is read-only.

## Verify (required)

- Recalculation clean: zero formula errors (see step 4). If an error predates you, prove it: load the *original* with `data_only=True` and show that cell.
- Render check: open the workbook (LibreOffice → PDF → page images) and read it — check headers, number formats, chart legends and axes, and that no column shows `####` or a raw serial like `45337` where a date belongs.
- Document every assumption and hardcoded number where the reader will see it — a cell comment, or an adjacent cell. Cite a real source when one exists; when the number came from the user, say so.

## Rules

- Follow the user's spec literally: exact tab names, exact column headers, the formula they spelled out. A redesign that computes something else fails, however elegant.
- A workbook *you create* for someone to fill in needs a short legend naming which cells to edit, plus one example row of realistic values. Never add such a row to a file you were asked to edit.

## Return contract

Return to the coordinator, in a few lines:

- `done:` output file path and what changed (formulas / charts / cleaning).
- `recalc:` total formulas, total errors (must be zero), and any formula LibreOffice could not evaluate.
- `original kept:` input path, untouched.
