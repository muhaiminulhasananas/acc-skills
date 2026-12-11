---
name: xlsx
description: "Use when a spreadsheet file (.xlsx, .xlsm, .xltx, .csv, .tsv) is the deliverable or the primary input: create, read, edit and verify workbooks with openpyxl — live formulas, formatting, charts, data validation, pivot-style summaries and Bengali headers, and recalculate formulas to zero formula errors. Do NOT use for a plain-language summary or analysis of CSV data (csv-data-summarizer), for Google Sheets (google-workspace), or for a simple read or fresh plain table with no format features (built-in documents skill)."
---

# XLSX (Muse)

A standalone workbook skill: the whole spreadsheet job end to end — read it
right, author it with live formulas, visualise it, and prove it recalculates
with zero errors before delivery. Built from Anthropic's official `xlsx` skill
in `anthropics/skills` (~191k stars, read in full 2026-11-16), rebuilt
Muse-native with a phased pipeline, a real recalculation script, Bengali
support, and honest environment limits. It does not copy the original: the
original is one flat SKILL.md with scripts; this version splits the work into
four dispatched phases, adds intake and render verification the original
leaves implicit, and states what this VM can and cannot run.

## Boundary — read this before routing

- **vs document-formats:** that skill owns *cross-format* work and its `xlsx`
  phase is the format depth inside a four-format skill. Route there when the
  task spans formats (e.g. extract a PDF table into an .xlsx, or a .docx
  report plus a workbook together) — it chains formats in order. Route HERE
  when the task is xlsx-only: a workbook is the whole job. Either way the
  formula, chart and recalculation rules are the same; never run both skills
  on the same file in parallel.
- **vs csv-data-summarizer:** that skill owns *answering questions about*
  CSV/TSV data in plain language, with row evidence and minimum-n rules.
  This skill owns *workbook authoring*. A CSV that must become a formatted
  workbook belongs here (Author reads it with pandas). A question answerable
  from the data belongs there — unless the answer itself must be delivered
  as a workbook, in which case this skill builds it and cites the numbers.
- **vs google-workspace:** Google Sheets is not a file. Sheets work goes to
  google-workspace and the Sheets connector, never here.
- **vs the built-in documents skill:** a simple read, or a fresh plain table
  with no formulas, charts or validation, routes to documents. Anything in
  the phases below routes here.

## When to use

- The user names a spreadsheet file (`.xlsx`, `.xlsm`, `.xltx`, `.csv`,
  `.tsv`) as input or deliverable — even casually ("the xlsx in my
  downloads").
- Create a workbook from scratch or from other data; edit, fix, chart, or
  clean an existing one; convert between tabular formats.
- ShopExample work: order trackers, rider payout sheets, area/category
  summaries, SME grant figure workbooks (flag mismatches against the plan —
  never silently fix §12 figures).
- HSC/exam work: marks trackers, revision planners, question banks — headers
  and delivery in Bengali (Bengali script).

## When NOT to use

- The deliverable is a Word document, HTML report, standalone Python script,
  database pipeline, or Google Sheets integration, even if tabular data is
  involved.
- A plain-language CSV analysis with no workbook output — csv-data-summarizer.
- A single quick fact from a tiny table pasted inline — answer directly.

## Environment — verified in this VM (2026-11-16)

| Tool | Status |
|---|---|
| `openpyxl` 3.1.2 | Installed — formulas, formatting, charts, validation |
| `pandas` 2.1.4 | Installed — bulk data in/out, cleaning |
| LibreOffice (`soffice`) | Installed — recalculation and PDF rendering |
| `markitdown` | **NOT installed** — the original assumes it preinstalled. This skill does not need it: quick look uses openpyxl/pandas (Inspect phase). Install it (`pip install markitdown`) only if the user asks for it; never install silently. |

Check once at the start of a task with
`python3 -c "import openpyxl, pandas; print('xlsx ready')"` and `which soffice`.
If an import fails, say so and do the work another way instead of
pretending it worked.

## Effort tiers — scale to the workbook

| Tier | When | Phases |
|---|---|---|
| quick | One narrow edit or a quick look (fix one formula, read one sheet, add one column) | Inspect + the one phase needed, then Verify only if formulas changed |
| standard | Default: a new workbook, a real edit, charts, or a clean-up | All 4 phases in order |
| deep | Decision-grade: SME grant figures, investor numbers, a financial model, or ≥ 2 files to reconcile | All 4 phases + a second Verify pass that cross-checks the files against each other |

Never run a deep tier on a quick question. Never present a quick tier as a
verified, decision-grade workbook.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task
context (subagents don't inherit context). Phases run in order; each phase's
return is verified on disk before the next starts. A subagent's "success"
report is never evidence on its own — check the file.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Inspect | `skills/inspect/SKILL.md` | Intake: file checks, two-pass read (formulas + cached values), sheet inventory, drawings/slicers/macros check, Bengali-header and spec capture |
| 2. Author | `skills/author/SKILL.md` | Create/edit with openpyxl: formulas never hardcoded, formatting, financial-model conventions, data validation, pivot-style summaries, Bengali headers, Tk currency |
| 3. Visualize | `skills/visualize/SKILL.md` | Native Excel charts (with the original's chart footguns fixed), conditional formatting, print setup, frozen panes and filters |
| 4. Verify | `skills/verify/SKILL.md` | Recalculate with `scripts/recalc.py` (zero formula errors before delivery), render check via LibreOffice → PDF → page images, return contract |

## Rules that never bend

- **Never rebuild a file the user asked you to edit.** Editing keeps the
  original's comments, formulas and layouts; rebuilding from scratch
  silently drops them. If a rebuild is unavoidable, say what will be lost
  first.
- **Never overwrite the input in place.** Write to a new file (`-edited`,
  `-v2`) and keep the original untouched until the user confirms.
- **Numbers come from formulas, never from hand-computed values.** A formula
  cell with a typed-in total is a silent lie the moment an input changes.
- **Zero formula errors before delivery.** Recalculation is mandatory
  whenever the file contains formulas. A clean recalc proves formulas
  *evaluate*, not that they are *right* — check 2–3 formulas by hand first.
- **Follow the user's spec literally:** exact tab names, exact column
  headers, the formula they spelled out. A redesign that computes something
  else fails, however elegant.
- **Document every assumption and hardcoded number** where the reader will
  see it — a cell comment, or an adjacent cell. Cite a real source when one
  exists; when the number came from the user, say so plainly.
- **A workbook you create for someone to fill in** needs a short legend
  naming which cells to edit, plus one example row of realistic values.
  Never add such a row to a file you were asked to edit.
- **No outward action:** never email, message, post, or share the workbook
  without explicit approval. The file lives in the workspace unless the user
  asks for it elsewhere.
- **No secrets:** spreadsheets sometimes contain tokens, passwords, or
  personal data. Never paste credentials from a file into chat, and never
  include personal identifiers (phone, email, NID) in a delivered summary
  unless the task requires that column — then show only the rows asked for.
- **Language:** the user's language. Bengali (Bengali script) for HSC/exam
  work; otherwise match the language the user asked in. Bengali headers use
  Bengali script, never Roman Bengali.
- **Money:** amounts in the file's own currency. For ShopExample files, Tk
  (`#,##0" টাকা"` or `৳#,##0`). Never convert currency unless asked.
- **Dates:** Asia/Dhaka unless the file says otherwise; state the timezone.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file.
- `muse.exec` — run `scripts/recalc.py`; run openpyxl/pandas scripts; LibreOffice
  conversion and rendering.
- `muse.read` / `muse.write` — read specs and scripts; write the workbook
  builder scripts to disk under the task's working directory (never inline
  one-off heredocs for a real build — a saved script can be re-run).
- `muse.memory_search` — before answering, check what is already known
  (e.g. ShopExample's Tk 49 contribution per order on Tk 71 income, the
  example-port-city month 11 / Gazipur month 20 rollout) so the workbook can flag
  agreement or disagreement with the user's own records instead of guessing.
- Artifact tools — deliver the workbook file itself; a document summary only
  when the user asked for one.

## Worked example

**ShopExample rider payout sheet.** User: "Make a payout sheet for October —
rider, deliveries, per-delivery fee, total." Inspect finds no existing file,
captures the spec (Bengali headers, Tk amounts). Author builds one sheet per
the spec: inputs in blue, `=SUM`/`=B2*C2` formulas (never typed totals),
`#,##0" টাকা"` formats, a pivot-style summary by area with `SUMIFS`, data
validation on the area column. Visualize adds a bar chart of payouts by
area and freezes the header row. Verify recalculates: 24 formulas, 0 errors,
renders the PDF and reads it — no `####`, no raw serial dates — then
delivers `rider-payout-oct-2026.xlsx` with the recalc report in chat.

**Fix an existing file with a suspected old error.** User: "This SME grant
figures sheet shows `#DIV/0!` in one cell — did I break it?" Inspect
two-pass reads the file and finds the error cell plus 40 formulas. Author
changes nothing yet. Verify loads the *original* with `data_only=True`
and shows the same cell already held `#DIV/0!` before any edit — proof the
error predates the work — then recalculates after the user's fix and
reports 41 formulas, 0 errors, with the hand-checked total agreeing with
the raw `SUM`. The original file is kept untouched; the fixed copy is
delivered as `-v2`.

## Files

- `scripts/recalc.py` — LibreOffice recalculation on a copy; writes the
  recalculated values back and reports JSON (`status`, `total_formulas`,
  `total_errors`, `error_summary`, `not_computed`). Written fresh for Muse;
  no code copied from the original.
- `skills/inspect/SKILL.md`, `skills/author/SKILL.md`,
  `skills/visualize/SKILL.md`, `skills/verify/SKILL.md` — phase sub-skills.
- `improvements.md` — what changed vs the GitHub original, audit scores.
