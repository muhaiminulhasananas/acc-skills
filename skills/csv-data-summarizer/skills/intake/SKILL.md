---
name: intake
description: "Use when starting a csv-data-summarizer run, before any statistics: check the file exists, sniff delimiter and encoding, validate headers, count rows, and infer each column's type — date detection by parsing values, never by column name alone."
---

# Intake (CSV Data Summarizer, Phase 1)

Your job: prove the file is readable and describe exactly what is in it. You
do no statistics, no trends, no summary. You return an intake report the
Compute phase trusts — if you get the delimiter or the header wrong, every
number downstream is wrong.

## What you receive

The file path (verbatim, as the user gave it), the user's question, and
today's date. If the path is relative, resolve it against `~/workspace`
first, then the working directory, and say which one matched.

## Steps

### 1. File exists and fits the budget

- `muse.exec`: `ls -la` the path; `wc -l` for a line count. If the file does
  not exist, stop and report the exact path tried — do not guess another path.
- Budget: max 50 MB / 500,000 rows. Above either, plan a deterministic sample
  (every k-th row, k = ceil(rows / 100,000)) and record the sampling rule in
  your return. The sample must be reproducible: same file, same sample.
- Never read a file outside the workspace or the user's uploads without
  saying where it came from.

### 2. Encoding

- Try `utf-8-sig` first (handles a BOM), then `utf-8`, then `latin-1` as a
  last resort. Record which encoding worked. `latin-1` never fails but can
  mangle text — if it is the one that worked, record it as a lossy fallback
  and flag it, so Compute notes the text columns may be garbled. If the file
  is binary or no decoding works, stop and report it — do not guess content.

### 3. Delimiter — sniff, don't assume

- Read the first 5 non-empty lines. Run `csv.Sniffer` on them via
  `muse.exec` (`python3 -c` with the `csv` module), then verify:
  the sniffed delimiter must produce the same column count on all 5 lines.
- Candidates in order: comma, tab, semicolon, pipe (`|`). A `.tsv` file
  should be tab — verify, don't trust the extension.
- If no delimiter gives a consistent column count, try: (a) the file may be
  single-column, (b) the first row may be a title, not a header (see step 4).
  If still unresolved, STOP and report what was tried. Never guess a delimiter
  and proceed.

### 4. Header row

- The first row is the header UNLESS: it is a title/blank row, it has
  duplicate names, or it has blank names. Check all three.
- Duplicate headers: rename deterministically (`name`, `name_2`, `name_3`)
  and record the rename. Blank headers: name them `col_N` (1-based position)
  and record it. Never silently drop a column.
- If the first row looks like data (all values numeric/dates and no text
  labels), the file may have no header — STOP and ask the user for headers
  or confirmation to treat row 1 as data with `col_N` names. One round only.
- Record: header row number, column names verbatim, column count.

### 5. Row counts

- Data rows (excluding header and blank lines), blank lines skipped, rows
  with the wrong column count (record how many, and the first 3 offending row
  numbers). A file with > 5% malformed rows is flagged "dirty" in your return
  and Compute must say so in the summary.
- Record the row-number base: row 1 = header, row 2 = first data row. Every
  later phase cites rows on this base.

### 6. Column types — infer from values, never from names

- For each column, sample up to 1,000 non-empty values and classify:
  - **numeric:** ≥ 95% of sampled values parse as numbers (strip currency
    symbols `Tk`, `$`, `৳` and thousand separators before parsing; record
    that you did).
  - **date:** ≥ 95% parse as dates under one format (try `YYYY-MM-DD`,
    `DD/MM/YYYY`, `MM/DD/YYYY`, `DD-Mon-YYYY` in that order; record the
    format that won and how many values failed it). A column named `date`
    whose values don't parse is NOT a date — record it as text and flag it.
  - **categorical:** text with ≤ 20 distinct values in the sample.
  - **text:** anything else. **mixed:** no type reaches 95% — record the
    split (e.g. "72% numeric, 28% text") and flag it.
- Record per column: type, non-empty count, missing count, distinct count
  (for categorical/text), and for dates the min/max.

### 7. Missingness snapshot

- Per column: missing count and % (missing = empty string or whitespace-only
  after stripping). Overall missing %. Columns > 20% missing are flagged
  "high missingness" — Compute must not build a claim on them without saying so.

## Return contract

Return exactly this, nothing else:

- **file:** path as resolved, size in bytes, encoding used, delimiter found
  (and how it was verified), sampled? (yes/no + sampling rule if yes).
- **shape:** data rows, columns, header row number, malformed rows (count +
  first 3 row numbers, or "none").
- **columns[]:** each with `name` (verbatim), `position` (1-based), `type`
  (numeric/date/categorical/text/mixed), `missing` (count + %), `distinct`
  (count, for categorical/text), `date_format` + `min`/`max` (for dates),
  `notes` (renames, currency stripped, mixed split, flags).
- **quality_flags[]:** "dirty" (> 5% malformed), "high missingness: <col>",
  "no usable header" (only if stopped), "mixed column: <col>", or "none".
- **blocked:** null, or the exact reason + what was tried (file missing,
  undecodable, delimiter unresolved, no header).

## Rules

- Read, don't assume: delimiter, encoding, header, and date-ness are all
  established from the file's bytes, never from the filename or column names.
- Never modify the source file. All notes go in your return, not in the data.
- Never invent a header, a delimiter, or a column type to keep going. A
  blocked intake is a correct result — report it and stop.
- Keep the intake report short and factual. No insights, no trends, no
  interpretation — that is Compute's job.
