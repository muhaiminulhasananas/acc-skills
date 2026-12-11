---
name: fix-and-report
description: Phase 4 of agnix — use when phases 2 and 3 have returned diagnostics and the user has decided what to fix. Apply only the approved safe fixes one at a time, re-lint every changed file, and deliver the final report with counts, the AGNIX_RESULT block, and the do-next list. Do NOT use to apply unsafe fixes or to edit any file the user did not approve; those stay as proposals.
---

# Fix and Report (Agnix, Phase 4)

Fix nothing the user did not approve. Report everything that was found, fixed, and left — including what was not checked.

## Inputs

- `diagnostics:` the combined lists from phases 2 and 3, with `fixable` flags and `proposal` text.
- `skipped:` the skipped-file list from phase 1.
- The user's fix decision: `none`, `safe-only`, or an explicit list of diagnostics to fix. No decision means `none` — read-only is the default.

## Steps

1. **Separate the diagnostics.** `safe_fixable`: `fixable: true` and the user approved fixing (safe-only, or the diagnostic is in the approved list). `proposals`: everything else that has a `proposal` — listed, never applied. `manual`: diagnostics with no safe fix — listed with the proposal text as guidance.
2. **Apply safe fixes one at a time.** Use `muse.edit` with the exact old text and the exact new text from the proposal. One edit per diagnostic; if the old text no longer matches the file, skip that fix, mark it `stale`, and say so. Never apply an unsafe fix: a description rewrite, a file deletion, a hook command change, an MCP entry change, or any edit that changes meaning is a proposal, not a fix.
3. **Re-lint the changed files.** Re-run the phase 2 and phase 3 checks on each changed file only (read the file again, apply the same table). Record `fixed:` as the drop in the fixable count across the re-lint, and `remaining:` as the diagnostics still present. A fix that was not re-checked is reported as `unverified`, never as `fixed`.
4. **Build the report.** No issues:
   ```markdown
   ## Validation Passed

   No issues found in agent configurations.

   - Files validated: N
   - Target: muse-native (no agnix binary run)
   ```
   Issues found:
   ```markdown
   ## Agent Config Issues

   | File | Line | Level | Rule | Message |
   |------|------|-------|------|---------|
   | SKILL.md | 3 | error | AS-004 | Invalid name |

   ## Summary

   - **Errors**: N
   - **Warnings**: N
   - **Fixable**: N
   - **Fixed**: N (after re-lint)
   - **Remaining**: N

   ## Do Next

   - [ ] Run the approved safe fixes for {fixable} issues
   - [ ] Review remaining issues manually
   ```
   After fixes, add a `## Fixed Issues` table (file, line, rule, fix applied) and a `## Proposals` section with the exact edit for each unsafe fix.
5. **End with the structured block.** Every report ends with the `AGNIX_RESULT` block so the caller can parse it:
   ```
   === AGNIX_RESULT ===
   {
     "path": ".",
     "target": "muse-native",
     "binary_run": false,
     "filesChecked": N,
     "errors": N,
     "warnings": N,
     "fixable": N,
     "fixed": N,
     "diagnostics": [
       {"file": "SKILL.md", "line": 3, "level": "error", "rule": "AS-004", "message": "Invalid name", "fixable": true}
     ],
     "skipped": [{"file": "...", "reason": "excluded"}],
     "not_checked": ["..."],
     "success": true
   }
   === END_RESULT ===
   ```
   `binary_run` is `false` unless `muse.exec` actually ran the `agnix` binary in this session. `success` is `false` only when the lint itself could not run (path not found, no files); findings in the configs are not a failure. If the block cannot be produced, show the raw diagnostics instead of reporting zero issues.
6. **State what was not checked.** Every report ends with: files skipped (with reasons), rules not run (from phases 2 and 3), and the sentence "Native lint — the agnix binary did not run in this session" unless it did.

## Example

Input: 3 diagnostics — AS-004 `fixable: true` (approved), AS-020 `fixable: false` (proposal: rewrite the description), PE-005 `fixable: false` (proposal: delete the line). The user approved safe-only fixes. Output: the AS-004 rename is applied and re-linted (`fixed: 1`), the other two appear under `## Proposals` with their exact edits, and the report ends with the `AGNIX_RESULT` block showing `errors: 0, warnings: 2, fixed: 1, remaining: 2`.

## Return contract

Return to the coordinator:

- `report:` the full Markdown report as above.
- `result_block:` the `AGNIX_RESULT` JSON object.
- `fixed:` / `remaining:` / `unverified:` counts.
- `files_changed:` the list of files actually edited.

## Rules

- Never edit a file the user did not approve fixing. A "fix everything" instruction without a list is treated as `safe-only`, never as approval for unsafe fixes.
- Never report a fix as done when the re-lint was skipped or the edit went stale.
- Never print a secret value in the report — a XP-SK-003 diagnostic appears as file and line only.
- The report says "muse-native" as the target unless the real binary ran, in which case it says `agnix <version>` with the version from `agnix --version`.
