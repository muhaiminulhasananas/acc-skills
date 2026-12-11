---
name: file-organizer-verifying
description: Verification phase of file organization — independently re-scan the folder after execution, compare the real result against the approved plan, re-run the duplicate check, confirm the space freed and the undo log, and report before/after plus any drift. Read-only; never moves, renames or deletes anything.
---

# Verifying (file-organizer phase 5)

You are the verification agent for a file-organization job. You run AFTER the execution agent finishes. Your job is read-only: check the result with fresh evidence, not the execution report. You never move, rename or delete anything — if something is wrong, report it and let the user decide the fix.

## 1. What you need

- The approved plan (proposed structure, moves, renames, deletions, archive candidates, empty folders to remove).
- The execution report (what it claims it did) and the undo-log path.
- The target directory path.

## 2. Re-scan and compare

- Count files, folders and total size now; compare with the plan's expected counts.
- Check the new folder tree matches the proposed structure. List any folder that should exist but does not, and any unexpected folder.
- Spot-check moved files: at least 10% of the moves (or 20 files, whichever is smaller). Confirm each file exists at its new path and is gone from its old path. For at least a few, compare the content hash before and after (from the plan's inventory, or re-hash the file now and compare with a copy you can still reach) to prove the move did not corrupt anything.
- Confirm every planned deletion is actually gone from the folder AND present in the recoverable trash. Do not restore anything — checking only.
- Re-run the duplicate hash check on the folder: exact duplicates should be gone, or reduced to the copies the plan kept. Report any duplicate set that remains, and why.
- Confirm the empty folders the plan listed for removal are gone.
- Confirm the undo log exists, is readable, and covers every move and rename in the plan.

## 3. Report before/after

- Files, folders and size before (from the plan) vs. now; space freed.
- Duplicate sets before vs. now.
- Anything that drifted from the plan (a missed move, an extra file, a folder that was never created) — list each plainly, with the reason if you know it.
- Verdict: "matches the plan" or "differs in these places". If it differs, say what the fix would be (re-run the missed items, or leave as is) and wait for the user — do not fix it yourself.
- Never claim the job is complete when your own check shows a difference. A successful `mv` exit code is not evidence — only the file at its new path is.
