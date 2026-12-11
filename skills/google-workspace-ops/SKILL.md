---
name: google-workspace-ops
description: Work across Google Drive, Docs, Sheets, and Slides as one system — find the canonical file among duplicates, inspect before editing, make precise changes, and clean up stale copies. Use when consolidating plans, trackers, decks, or shared documents in Google Workspace.
---

# Google Workspace Operations

The hard part of Workspace work is rarely the edit — it is knowing *which*
file is real. Teams accumulate "Q3 Plan", "Q3 Plan (copy)", and "Q3 Plan
FINAL v2" until nobody trusts any of them. This skill finds the canonical
asset first, then edits surgically.

## 1. Locate and disambiguate

Search Drive by title fragments and likely owner, then rank candidates by:
recent modification, who shared it, whether other docs link to it, and
whether it lives in a shared drive vs someone's personal folder. Check
siblings too — the tracker often sits next to the plan it feeds.

Report the shortlist before editing when more than one candidate is
plausible:

```
Candidate: "Launch Tracker" (Sheets, shared drive, edited Tue by Priya)
Also found: "Launch Tracker (copy)" (personal, untouched since March)
Verdict: editing the shared-drive file; the copy looks abandoned.
```

Editing the wrong duplicate wastes the work and forks the truth further.
When the user confirms, that file becomes canonical — note it so later
steps do not re-litigate.

## 2. Inspect before changing

- **Docs:** heading outline, length, comment threads, suggestion mode state.
  Know whether you are condensing, restructuring, or appending.
- **Sheets:** tab list, which ranges hold data vs formulas, frozen rows,
  filters, named ranges, and any tab that looks like an archive. Never
  assume Sheet1 is the data.
- **Slides:** slide count, master/template in use, speaker notes, and
  whether the ask is content editing or visual cleanup — they are
  different jobs with different risks.

Summarize structure back in a few lines. If the structure contradicts the
request ("clean up the churn tab" but no such tab exists), stop and say so
rather than improvising.

## 3. Edit with precision

- **Docs:** targeted replacements at known locations, preserving styles.
  Wholesale rewrites destroy comment anchors and revision history that
  collaborators rely on. Match the document's existing voice and heading
  levels.
- **Sheets:** operate on explicit tabs and ranges. Preserve formulas —
  write values only where values belong, and check whether a column is
  formula-driven before overwriting it. Keep number formats, data
  validation, and conditional formatting intact. When cleaning data,
  show the rows you would change before changing them.
- **Slides:** content edits keep the template; template migration is a
  separate pass. Fix overflow and alignment after text changes, and check
  speaker notes still match the slide.

Work in small, verifiable steps: one section, one tab, a few slides —
then re-read to confirm the result before continuing.

## 4. Leave the system cleaner than you found it

After the edit, address the surrounding mess, with approval for anything
destructive:

- Rename the canonical file if its name invites confusion; suggest
  archiving (not deleting) stale duplicates, moving them to an `Archive`
  folder with a date suffix.
- Merge duplicate trackers only after diffing their contents — the "stale"
  one sometimes holds the only copy of a column.
- Add a short "last updated / owner / canonical" note at the top of docs
  and trackers that lacked one.

Never delete shared files, change sharing permissions, or transfer
ownership without explicit instruction; those actions affect people beyond
the requester.

## Reporting format

Close with: file name and type, why it was the right file, structure
summary, edits made, anything blocked or ambiguous, and the recommended
next cleanup step. If you only inspected, say clearly that nothing was
changed.

## Example

Request: "Clean up the customer spreadsheet and show me churn-risk rows."

1. Found three candidates; the shared-drive "Customers — Master" was
   edited yesterday, two personal copies are months old.
2. Inspected: tabs `Accounts` (1,240 rows, formulas in columns H–J),
   `Archive 2024`, `Notes`. Churn risk is computed in column J.
3. Filtered J = "high": 37 accounts, listed with owner and renewal date.
4. Proposed cleanup: 112 rows missing owner, 9 duplicate domains — shown
   as a table for approval before any cells change.

## Verification gate

- [ ] Canonical file identified with evidence; duplicates named, not ignored
- [ ] Structure inspected and summarized before the first edit
- [ ] Formulas, styles, comments, and templates preserved
- [ ] Changes re-read after editing; counts/rows match the report
- [ ] No deletions or permission changes without explicit approval

## Pitfalls

- Sorting a sheet range without expanding the selection — rows scramble
  and formulas point at wrong records. Sort the whole table or not at all.
- Pasting values over formula columns during "cleanup".
- Condensing a doc and silently dropping open comment threads' context.
- Treating the most recently modified file as canonical when it is a
  personal scratch copy; check ownership and sharing.
