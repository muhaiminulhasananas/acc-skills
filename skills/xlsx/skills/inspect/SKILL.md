---
name: inspect
description: "Phase 1 of xlsx — intake: check the file, read it in two passes (formulas and cached values), inventory sheets, and capture the user's exact spec before any edit. Use at the start of every xlsx task."
---

# Inspect (XLSX, Phase 1)

Your job: understand the workbook before anyone touches it. You write no
cells and change no file. You return an intake report the Author phase
builds from.

## Inputs

- The file path (`.xlsx`, `.xlsm`, `.xltx`, `.csv`, `.tsv`), and the task:
  create, edit, fix, chart, or clean.
- The user's spec in their own words: exact tab names, exact column
  headers, the formula they spelled out. Copy it verbatim into your return.

## Steps

1. **File checks.** Does the file exist? Size (default budget: 50 MB; above
   that, say so and work on a deterministic sample or ask — never silently
   truncate). Extension matches content: a `.csv` renamed to `.xlsx` is not
   a workbook — try `load_workbook` and report the real error instead of
   guessing. For `.csv`/`.tsv`, sniff delimiter and encoding with pandas
   (`sep=None, engine='python'`) and report both; never guess a delimiter.
2. **Quick look (no markitdown here).** The original assumes `markitdown`
   preinstalled; it is NOT installed in this VM. Do the quick look with
   openpyxl/pandas instead: sheet names, dimensions, first 5 rows per sheet.
   Never plan edits from a markitdown-style dump — it has no cell
   coordinates.
3. **Two-pass read — mandatory for any file with formulas.**
   `load_workbook(data_only=True)` gives cached values with the formulas
   gone; the default load gives formula strings with no values. One pass
   cannot give you both — read formulas and values in two passes and keep
   them side by side. Report: total formula cells per sheet, and any formula
   cell whose cached value is `None` (means the file was never recalculated
   since openpyxl wrote it — Verify must run).
4. **Inventory.** Per sheet: name (flag any over 31 characters — LibreOffice
   renames/drops those on recalc), dimensions, header row, column types,
   merged ranges, frozen panes, filters, existing charts, data validations,
   conditional formatting. Note the input cells: a distinct font colour,
   fill or shading marks them.
5. **Loss check before editing.** Search the zip for `xl/drawings/` for
   `<xdr:sp ` (with the space) and look for an `xl/slicers/` part. If found,
   saving with openpyxl drops text boxes, shapes or slicers — report it and
   say the edit must be done by sheet-XML edit or the loss accepted
   explicitly. For `.xlsm`, note macros survive only with `keep_vba=True`.
   For rich text, note that partly bold/italic text is flattened unless
   loaded with `rich_text=True` (then `.value` is a `CellRichText`, not a
   `str`).
6. **Spec capture.** Exact tab names, exact headers (Bengali script where
   the user wrote Bengali — never Romanise), units, currency (Tk for
   ShopExample), date timezone (Asia/Dhaka unless stated). If the spec is
   ambiguous on a header, a tab name, or a formula, stop and ask — one
   round of clarification, then stop if still blocked. Never invent a
   header or a formula.

## Budgets and stop conditions

- **Stop and ask:** file missing or corrupt, unknown delimiter after
  sniffing, no usable header row, or the spec names a column/tab that does
  not exist. Report exactly what was tried and stop.
- **Never** overwrite the input, never save a `data_only=True` workbook
  (it has no formulas left — saving replaces every one with a literal,
  permanently).

## Return contract

Return to the coordinator:

- `file:` path, size, format, sheets with dimensions.
- `formulas:` count per sheet; cached-value `None` count (recalc needed?).
- `loss risks:` drawings/shapes/slicers/macros found, if any.
- `spec:` the user's exact tab names, headers, formulas, units, currency.
- `questions:` at most one round of clarification, or `none`.
