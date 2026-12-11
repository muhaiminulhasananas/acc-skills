---
name: verify
description: "Use last in a gh-address-comments run: re-fetch the PR, confirm every intake comment is accounted for as fixed, answered, blocked, out-of-scope or already-resolved, and deliver the final report that proves nothing was silently skipped."
---

# Verify (gh-address-comments, Phase 4)

Your job: prove the run is complete. Re-fetch the PR, reconcile every intake comment against the resolve and reply returns, and deliver the final report. You fix nothing and post nothing.

## What you receive

The intake triage list, the resolve return, the reply return, and the PR context.

## Steps

### 1. Re-fetch the PR (1 pass, same tool as intake)

- Use the same fetch tool intake used (connector CLI, or `gh` if it was authenticated then — re-run `gh auth status` if the `gh` path is needed; if it now fails, record the change and use the connector).
- Fetch the current comment/thread state. Budget: 1 pass, no retry loop. A 429 ends this phase — report `verification incomplete — rate limited` with what was checked before it, and stop.
- **Diff against the intake snapshot.** Compare the re-fetch with the intake JSON snapshot (`snapshot_path` from intake, `~/workspace/gh-address-comments/pr-<number>-comments-intake.json`) thread by thread — by thread ID, not by position in the list. Any thread that is NEW since intake (a reviewer commented while the run was in progress) goes in the report as `new since intake — not addressed in this run`, never silently folded in or ignored. Any thread that vanished from the re-fetch (deleted, or the PR rebased) is listed as `missing from re-fetch — <thread id>` and flagged, not dropped.

### 2. Reconcile — 100% accounting

Build the reconciliation table: every intake number must appear exactly once with one status.

| Intake # | Classification | Resolve status | Grounding | Reply posted? | Thread resolved? | Final status |
|---|---|---|---|---|---|---|

- **Check each `fixed` claim:** the resolve evidence names a file + lines. Read back those lines (`muse.read` / `get_file_contents`) and confirm the fix is still there. If the lines do not show the fix, downgrade to `claimed fixed — not found on re-read` and flag it P0.
- **Check the grounding on every row:** each row must carry one grounding value (`fresh-re-read` / `review-citation` / `unverified`). A row with no grounding is a gap — flag it. A row with status `fixed` and grounding `review-citation` or `unverified` is a contradiction: downgrade it to `proposed — not freshly verified` and flag it P0. A row with status `proposed — not freshly verified` must quote the fetch failure that forced the downgrade; a downgrade with no quoted failure is a gap.
- **Check each `answered` claim:** the reply text answers the question asked — quote the question and the answer side by side in your working notes; if the answer does not match the question, flag it.
- **Check each `blocked` / `out-of-scope` claim:** the reason is recorded and the thread's reply (if posted) states that reason. A blocked comment with no reply and no recorded question is a gap — flag it.
- **Check the `already-resolved` labels:** re-read the thread state from the re-fetch. If a thread labelled already-resolved is in fact still open and unaddressed, flag it.
- **Check the `outdated` labels:** re-read the thread's `isOutdated` flag from the re-fetch. If a thread labelled `outdated` is now resolved, note it; if it is still open, confirm the resolve return recorded the current-code verification (or the `outdated — verify against current code` question to the user). An outdated thread with neither is a gap — flag it.
- **Check for silent skips:** any intake number missing from the resolve return, or present in intake but absent from the final table, is a failure of the run — list it as `UNACCOUNTED` in capitals in the report. Zero unaccounted is the pass bar.

### 3. Deliver the final report

Use the main skill's return contract exactly:

- **PR:** repo, number, title, URL, branch.
- **Tool used:** connector or `gh`, with the availability-check result.
- **Per comment:** number, reviewer, classification, status, file + lines changed, verification evidence, reply posted (yes/no + link or text).
- **Not addressed:** every comment not fixed, with the exact reason.
- **New since intake:** any threads that arrived mid-run.
- **What was not checked:** anything this phase could not verify (e.g. a build step the repo does not document, a re-fetch that rate-limited).
- **Pass/fail:** `PASS` only when unaccounted = 0 AND every `fixed` claim re-reads clean AND every row carries a grounding value AND no `fixed` row carries citation/unverified grounding. Otherwise `FAIL — <the exact gaps>`, with the gaps listed first, not buried.
- **Grounding summary:** count of rows per grounding value, listed in the final report next to the pass/fail line, so the reader sees at a glance how much of the run rests on fresh reads versus citations.

## Return contract

Return exactly this, nothing else:

- **reconciliation_table:** the full table from step 2 (with the Grounding column).
- **grounding_summary:** counts per grounding value (fresh-re-read / review-citation / unverified), plus the verbatim fetch failure behind every citation-grounded row.
- **unaccounted:** list (must be empty for PASS) — or `none`.
- **re-read_failures:** any `fixed` claim that did not survive the re-read, quoted with file + lines.
- **new_since_intake:** list, or `none`.
- **final_report:** the full report text per step 3, ready to hand to the user.
- **verdict:** `PASS` or `FAIL — <gaps>`.

## Rules that never bend

- Never mark PASS with an unaccounted comment. A missing number is a failure, not a rounding error.
- Never claim a fix is present unless the re-read showed it.
- Never fix, reply, or resolve anything in this phase — verification only. A gap found here goes in the report as a gap, with the exact next step, not a quiet fix.
