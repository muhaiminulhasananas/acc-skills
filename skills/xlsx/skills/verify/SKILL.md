---
name: verify
description: "Phase 4 of xlsx — recalculate with scripts/recalc.py, require zero formula errors, render-check via LibreOffice to PDF, and report the verdict. Use last on every xlsx task that wrote or changed formulas, and after Visualize."
---

# Verify (XLSX, Phase 4)

Your job: prove the workbook is right before anyone delivers it. You change
no data and add no features. You run the checks, read the results, and give
a verdict: deliver, fix, or stop.

## Inputs

- The output file path from Author/Visualize, and their returns (formula
  counts, assumptions, charts added).
- The original input path, for the pre-existing-error proof below.

## Steps

1. **Recalculate — mandatory whenever the file contains formulas.**
   openpyxl writes formulas as strings with **no cached values**; until
   recalculation every formula cell reads back as `None` to anything
   reading cached values. Run:
   ```bash
   python3 scripts/recalc.py output.xlsx [timeout_seconds]   # default 30
   ```
   LibreOffice computes the formulas **on a copy**; only the computed
   values go into the file. You get JSON: `status` (`success` |
   `errors_found`), `total_formulas`, `total_errors`, and an
   `error_summary` naming up to 100 cells per error type
   (`locations_truncated` says how many it withheld — trust
   `total_errors`, not the length of the list). Fix what it names and run
   it again. **JSON with an `error` key instead of a `status` means nothing
   was recalculated**, and only that case exits non-zero — `errors_found`
   exits 0, so never treat a clean exit as a clean workbook.
2. **Zero formula errors before delivery.** The one exception is
   `not_computed`: formulas LibreOffice cannot evaluate, even on `success`
   — a function it lacks (`_xlfn.XLOOKUP`, `_xlfn.LET`…) or a link to
   another workbook (`='[1]Returns Analysis'!$B$2`). They keep what they
   held: after an openpyxl save, nothing until Excel opens it. For their
   numbers sooner, read the original with `data_only=True`; keep the
   formulas. A sound formula depending on a listed one reports `#NAME?`
   too: leave it and tell the user. A cell that tests one
   (`IFERROR(B1,0)`) gets LibreOffice's fallback, and a kept value may be
   stale: say so. If you think an error predates you, prove it: load the
   *original* with `data_only=True` and look at that cell. An error you
   introduced looks exactly like one you inherited.
3. **A green recalc proves formulas *evaluate*, not that they are *right*.**
   An off-by-one range or a reference to the wrong row yields a clean,
   error-free file with wrong numbers. Check 2–3 formulas by hand first:
   read the recalculated values back with `load_workbook(data_only=True)`
   and confirm they pull the values you expect, before declaring the
   workbook done. For a pivot-style summary, confirm its grand total
   against a plain `SUM` of the raw column — report both numbers.
4. **Render check.** Convert with LibreOffice to PDF and render pages as
   images (`soffice --headless --convert-to pdf`, then `pdftoppm`), then
   read the images — text extraction alone never proves the layout. Check:
   headers (Bengali headers render in Bengali script, not boxes or
   mojibake), number formats, chart legends and axes, and that no column
   shows `####` or a raw serial like `45337` where a date belongs. A
   malformed workbook (an unclosed quote in a number format, a defined
   name starting with `=`, duplicate or empty table headers) is saved as
   written and Excel may offer to repair the file — if the render fails,
   say which part could not be read and what would read it.
5. **Timeouts.** Large workbooks may need a longer timeout than the
   default 30 seconds. If recalc times out, re-run with a longer timeout
   and say so — never report a timeout as a clean workbook.

## Return contract

Return to the coordinator:

- `verdict:` deliver / fix / stop.
- `recalc:` total formulas, total errors (must be zero), `not_computed`
  cells if any, and any formula LibreOffice could not evaluate.
- `hand-check:` the 2–3 formulas checked by hand, with expected vs actual
  values; summary grand total vs raw `SUM`.
- `render:` pages read, what was checked, and any layout defect found
  (`####`, serial dates, broken Bengali, chart overlap) — or what could
  not be rendered.
- `original kept:` input path, untouched — yes, with its path.
