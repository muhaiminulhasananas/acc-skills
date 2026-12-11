---
name: visualize
description: "Phase 3 of xlsx — native Excel charts, conditional formatting, print setup, frozen panes and filters. Use after Author, whenever the workbook must be read at a glance or printed."
---

# Visualize (XLSX, Phase 3)

Your job: make the workbook readable. Charts, conditional formatting, and
print layout — all native Excel features, so they survive in Excel and in
LibreOffice. You add no data and change no formula.

## Inputs

- Author's return: output file path, sheet layout, which ranges hold the
  series to chart and the summary tables.
- The user's chart ask, if any ("bar chart of payouts by area"). If they
  asked for no chart, add at most one — only if the data obviously supports
  it — and say you added it. Never pad a workbook with charts nobody asked
  for.

## Steps

1. **Charts — build with openpyxl, with the original's footguns fixed.**
   On every new chart set `chart.roundedCorners = False`, `.overlay =
   False` on the legend and on each title (`chart.legend`, `chart.title`,
   `chart.x_axis.title`, …), and (except pie/doughnut)
   `chart.x_axis.delete = False` and `chart.y_axis.delete = False` — or
   Excel may draw the title or legend over the plot, round the frame, or
   draw no axes. With a `DateAxis`, set `chart.y_axis.crossAx = 500`, or
   Excel may offer to repair the file.
2. **Chart choice.** One series over categories → column/bar. Change over
   time → line (with a `DateAxis` for real dates). Share of a whole with
   ≤ 6 slices → pie/doughnut; more slices → bar, never pie. Two series on
   different scales → two axes, labelled, never a hidden scale. Every chart
   gets a title that states what it shows and axis titles with units
   (`Payout (Tk)`). Data labels only when they add information; never
   label every bar of a 30-bar chart.
3. **Chart data must come from cells, never typed arrays.** Reference the
   summary table Author built (`Reference` / `NumDataSource` from cell
   ranges). If the summary table does not exist yet, send the work back to
   Author — do not compute chart values in Python and hardcode them.
4. **Conditional formatting.** Sparingly, and only rules the user can read
   back: data bars or colour scales for a value column, or a red fill for
   values over a threshold the user named (e.g. delivery fee < 0, order
   value far above the rest). State the rule and its range in the return.
   Never use conditional formatting to hide an error — an error cell is
   Verify's job, not a colour's.
5. **Readability.** Freeze the header row (`freeze_panes`), add filters to
   data tables, set column widths so headers fit (Bengali headers are wider
   than Latin ones — check the render, don't guess), wrap long header text,
   set row heights where wrapping needs it. Zeros render as `-` in currency
   columns (`#,##0;(#,##0);-`).
6. **Print setup.** Set print titles (repeat the header row), fit-to-page
   only when the user asked for printing, page orientation that fits the
   widest table, and a footer with the file name and date (Asia/Dhaka).
   Never set a print area that cuts off a column.

## Rules

- Never change a value or a formula. Never add a chart whose numbers are
  not already in the sheet.
- A chart that LibreOffice cannot render in the Verify render check is
  reported, not hidden: say which chart and what the render showed.

## Return contract

Return to the coordinator:

- `done:` output file path (same file Author produced, edited in place by
  this phase only — the original input is still untouched).
- `charts:` type, title, and data range of each chart added.
- `formatting:` conditional-formatting rules with ranges, frozen panes,
  filters, print setup.
- `needs verify:` yes — Verify re-renders after this phase.
