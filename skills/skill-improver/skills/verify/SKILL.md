---
name: skill-improver-verify
description: Phase 4 of skill-improver — re-validate the improved skill, re-check discoverability, test it on a small sample task, and report before/after with an improvement log.
---

# Verify (Skill Improver, Phase 4)

Prove the improvement worked — or say honestly that it is unproven. A validator pass is required; a sample-task test is required where one is possible; both are reported.

## Inputs

- The target skill path and the audit score before (X/10).
- Improve's `applied` and `skipped` lists.

## Steps

1. **Re-run the validator.** `python3 ~/.claude/skills/skill-creator/scripts/quick_validate.py <skill-path>` — it must say "Skill is valid!". If it does not, the improvement is reverted: restore the files to their pre-improve state and report the failure. Never deliver an unvalidated skill.
2. **Re-run the audit's failed checks only.** Score the skill again on the checks that failed before. Report score before → after. A check that still fails stays on the open list.
3. **Re-check discoverability.** Run the same 2–3 `muse.skill_search` phrasings audit used. Report rank before → after for each.
4. **Sample-task test, where possible.** Run the improved skill on ONE small task it is built for (e.g. for the router: route one sample task and check the pick is right; for a document skill: run one small format task). Where a live run is not possible in this session, say so plainly and mark the test "not run" — never claim a test that did not happen. Where a with/without comparison is cheap (run the same prompt with the skill loaded vs plain tools), do it and report both outputs in one line each.
5. **Write the improvement log.** Append to `<skill>/improvements.md`: date, audit score before → after, applied fixes, skipped fixes, open proposals, sample-test result. If the file does not exist, create it. This is how the next run sees the trend (the history idea from grandamenium's skill-optimizer).
6. **Report before/after.** What changed, what got better (with the numbers), what is still open, what is still untested.

## Return contract

Return to the coordinator:

- `valid:` "Skill is valid!" or the failure + revert note.
- `score_before:` X/10 → `score_after:` Y/10, with the checks that still fail.
- `discoverability:` phrasing → rank before → rank after.
- `sample_test:` what was run, what happened, or "not run" with the reason.
- `log:` the path of the improvements.md entry.
- `open:` proposals and untested items still outstanding.

## Rules

- Validation is a hard gate. No pass, no delivery — revert and report.
- A sample test that was not run is reported as "not run", never faked.
- Before/after numbers come from re-running the same checks and queries, not from memory.
- The log is appended, never rewritten — history is the point.
