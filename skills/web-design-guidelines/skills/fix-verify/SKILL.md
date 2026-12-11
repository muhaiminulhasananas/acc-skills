---
name: web-design-guidelines-fix-verify
description: Phase 4 of web-design-guidelines — fix P0 and P1 findings from the audit, re-run the audit, and report before/after counts and what remains.
---

# Fix & Verify (Web Design Guidelines, Phase 4)

Fix what the audit found, then prove the fix with a second audit. A fix that was never re-checked is reported as unconfirmed, never as done.

## Inputs

- The audit return from phase 3: grouped findings, counts, verdicts, and the `not_checked` list.
- The rulebook from phase 2 (the fix must satisfy the rule as written, not a weaker reading of it).

## Steps

1. **Handle a read-only target.** When the audit target cannot be modified (read-only input, a file owned by another task), copy it to a scratch file under the run's working folder and apply every fix to the copy. The original is never modified. Re-audit the copy in step 3. Report the scratch-copy path in the return contract.
2. **Order the work.** P0 first, then P1, then P2. Quick tier: report the findings and stop — no fixes are applied in quick tier unless the user asked for them. Quick tier applies only when the scope pinned it (read-only target or audit-only request); a standard or deep run always runs the fix loop, on the target or on its scratch copy.
2. **Fix one finding at a time.** Each fix cites the finding it closes (`src/Button.tsx:42`). A fix that changes behaviour beyond the finding — a redesign, a new component, a changed label — is listed separately and needs the user's approval before it is applied.
3. **Re-run the audit.** After all P0/P1 fixes, run phase 3 again on the changed files and the re-rendered page at the pinned viewports. The re-run checks the full rulebook, not only the fixed lines — a fix that breaks another rule is caught here.
4. **Count before and after.** Record the P0/P1/P2 counts from the first audit and from the re-run. A finding that remains after the re-run is listed as remaining, with its file and line.
5. **Stop at the cap.** Maximum 2 fix-and-verify rounds. If P0 findings remain after round 2, stop and report them as remaining. Never loop a third time without the user asking for it.
6. **Report.** Per the return contract below. The report names the files changed and the lines changed.

## Return contract

Return to the coordinator:

- `fixed:` one line per fixed finding — `file:line - what changed`.
- `counts_before:` P0 = n, P1 = n, P2 = n (first audit).
- `counts_after:` P0 = n, P1 = n, P2 = n (re-run audit).
- `remaining:` each finding still open after the final round, with file and line, or `none`.
- `unconfirmed:` each fix that could not be re-checked (a viewport that could not be rendered, a preview that could not be opened), with the reason.
- `files_changed:` the list of files edited, with the lines changed in each.
- `scratch_copy:` the scratch-copy path when the target was read-only, or `none`.
- `verdicts_after:` one line per rule group after the re-run.

## Rules

- Never mark a finding fixed without a re-run that shows it gone.
- Never apply a fix that contradicts the rulebook or the user's brief. When the rule and the brief conflict, stop and ask the user which one wins.
- Never deploy, publish, or post as part of a fix. Outward action needs the user's explicit approval for that action.
- Never claim the page passes when findings remain. The report lists what remains in plain text.
