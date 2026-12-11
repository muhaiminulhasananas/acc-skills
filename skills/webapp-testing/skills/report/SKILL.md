---
name: webapp-testing-report
description: Phase 4 of webapp-testing — compile the test run into a pass/fail report with evidence: per-flow verdicts, issues with reproduction steps, a regression diff against the previous report if one exists, one-line verdict, and an ordered fix list.
---

# Report (Webapp Testing, Phase 4)

The report is the deliverable. If it is vague, the whole test was vague.

## Inputs

- The smoke phase's result (URL, app type, ready/not-ready).
- The flows phase's graded flows and issues.
- The errors phase's console and network findings.
- The path of a previous report, if the user gave one (for the regression diff).

## Steps

1. **Build the per-flow table.** One row per flow: flow name, verdict (PASS / FAIL / NOT TESTED / COULD NOT VERIFY), and the evidence behind it — screenshot path, console line, or HTTP status. Every row has evidence; a row without evidence is marked COULD NOT VERIFY, never PASS. Example row: `| Add product | FAIL | Negative price accepted; screenshot test-reports/negative-price.png |`.
2. **List the issues with reproduction.** For each FAIL: exact steps from a known starting state, expected result, actual result, severity (blocks the main flow / breaks data / confuses / cosmetic), and the screenshot path. Order them by severity, then by flow order. An issue without reproduction steps does not go in the list.
3. **Diff against the previous report, if one was given.** Compare verdicts flow by flow: newly passing, newly failing, still failing, no longer tested. Say in one line whether the app got better or worse since the last run. If no previous report exists, say so — do not invent a baseline.
4. **Write the mandatory "Not tested" section.** In the saved report, before the verdict, add a `## Not tested` section listing every flow graded NOT TESTED or COULD NOT VERIFY, with the reason for each. If Pass 2 never ran, the section lists every planned flow with the reason "live-browser pass never ran", and the verdict line reads `NOT READY — no live-browser pass ran`. A report without this section is incomplete.
5. **Record the brief path for a later run.** Write the saved browser-brief file path into the report, so a later run can resume Pass 2 without re-planning the flows. If no brief was written, write "no brief" and say why.
6. **Write the one-line verdict.** READY (every flow that matters passed and no blocking errors) or NOT READY (any main-flow FAIL or blocking error). A run where the main flows were NOT TESTED is NOT READY — untested is not working.
7. **Write the top 3 fixes.** The three issues that matter most, in order, each with its reproduction steps and evidence. If there are fewer than three issues, list only the real ones — never pad the list.
8. **Save the report file.** Write the full report as Markdown to `~/workspace/test-reports/<app>-<YYYY-MM-DD>.md` unless the user named a different folder, and return its path.
9. **Stop the dev server, if one was started.** If a dev server was started in the smoke phase, stop it now and say so — or say it is still running and why.

## Return contract

Return to the coordinator:

- `verdict:` READY or NOT READY, one line, with the reason. If Pass 2 never ran, the line reads `NOT READY — no live-browser pass ran`.
- `pass2:` ran / never ran.
- `flows_table:` the per-flow verdicts with evidence.
- `issues:` the ordered issue list with reproduction steps and severity.
- `regression:` newly passing / newly failing / still failing / no baseline, if a previous report was given.
- `top_fixes:` the top 3 fixes.
- `report_path:` the saved report file.
- `brief_path:` the saved browser-brief file path, or "none" if no brief was written.
- `not_tested:` flows not reached and why — never hidden.

## Rules

- Never report "the app works" from a partial run. Say which flows were tested and which were not, in the same message as the verdict.
- Never pad the fix list, never soften a FAIL to make the verdict look better. A FAIL is a FAIL until a re-test passes it.
- Never claim a regression improved or worsened without the previous report in front of you.
- The report file is the record. The chat summary is the headline — verdict, top fixes, what was not tested. The file holds the full evidence.
