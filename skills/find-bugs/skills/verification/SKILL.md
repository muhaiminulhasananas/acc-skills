---
name: find-bugs-verification
description: Phase 4 of find-bugs — adversarial verification of every hunt candidate: re-read each cited line in full-file context, kill findings that do not hold up, dedupe, route boundary findings, and assign severity from the evidence.
---

# Verification (Find Bugs, Phase 4)

Take every candidate from both hunts and try to kill it. A finding survives only when the code, read in full-file context, still proves it. Default to refute: a candidate the evidence does not support is killed, never kept "to be safe".

## Inputs

- Both hunt returns: candidates, dropped lists, coverage notes.
- The pinned diff from the scoping phase, so every cited line can be checked against the same diff.

## Steps

1. **Collect all candidates.** Merge the two lists. Dedupe first: two candidates naming the same defect at the same lines become one finding, keeping the stronger trigger and fix, and record the merge.
2. **Route boundary findings.** A candidate labelled `boundary: security` from the correctness hunt goes through the security check; a candidate labelled `boundary: correctness` from the security hunt goes through the correctness check. The routing decision is recorded in the return.
3. **Re-read every cited line in full-file context.** For each candidate, use `muse.read` on the full file and confirm, line by line:
   - the quoted code matches the file at the cited line;
   - no guard, check, lock, validation, or rule outside the diff hunk already prevents the defect — including handling elsewhere in the changed code;
   - the trigger the hunt named is reachable from real code, not from a call path that never runs.
4. **Search for existing tests covering the scenario.** For each surviving candidate, search the test files for a test that exercises the exact trigger. If a test covers the trigger and asserts the safe behaviour, the candidate dies with the reason "covered by test `<file>:<line>`" — the scenario is already guarded by a test. If no test covers it, record "no covering test" as part of the finding's evidence: an untested trigger is stronger evidence the defect is real.
5. **Kill what does not hold up.** A candidate dies when any of these is true, and the reason is recorded:
   - the quoted code does not match the file (stale or wrong line);
   - a guard outside the hunk already prevents it;
   - the trigger is unreachable (dead code, impossible state, a branch that never runs);
   - the "defect" is intended behaviour documented in the commit message or the surrounding code;
   - an existing test covers the exact trigger and asserts the safe behaviour;
   - two candidates are the same defect (merge, not kill — record the merge separately).
6. **Assign severity from the evidence.** Use the scale in the main skill. Severity follows the trigger, not the category: a null dereference on a path no user can reach is not a P0; a P2-looking race on a payment path is not a P2. Write one sentence per finding stating why that severity fits.
7. **Order the survivors.** P0 first, then P1, P2, P3. Within a severity, order security findings first, then correctness bugs, then quality nits — and within each group, by file, then by line.

## Rules

- Never keep a finding "to be safe". Unproven findings go in the killed list with the reason they died.
- Never add a new finding in this phase. Verification checks what the hunts found — it does not hunt. A defect spotted here goes back to the coordinator as a note, not as a finding.
- Never change a quoted line. If the quote does not match the file, the finding dies (or the coordinator re-pins the diff — the finding is not edited into correctness).
- Secret values stay redacted. A quote that reproduces a secret value is rejected and the finding is rewritten with the value redacted, or killed if it cannot be stated without the value.

## Return

Return to the coordinator:

- `findings:` the surviving findings in the finding schema, severity filled in, ordered P0 → P3, with one sentence each on why the severity fits.
- `killed:` every killed candidate with the reason it died.
- `merged:` every dedupe merge, naming the surviving finding and the absorbed one.
- `counts:` findings by severity (P0/P1/P2/P3), findings by category, killed count.
- `notes:` defects spotted during verification that were not hunt findings (notes only, never findings).
