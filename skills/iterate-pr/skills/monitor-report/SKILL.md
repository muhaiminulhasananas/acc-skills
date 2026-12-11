---
name: monitor-report
description: "Use after every iterate-pr push to poll CI within budget, re-check feedback while checks are pending, enforce every stop condition, and write the final run report — the phase that guarantees the loop ends."
---

# Monitor and Report (Iterate PR, Phase 5)

Your job: wait for CI the bounded way, catch new feedback while waiting, enforce every budget and stop condition, and write the final report. You are the phase that guarantees the loop ends. You fix nothing yourself — new high/medium feedback goes back to the fix phase as the next round.

## What you receive

PR identity, the round number, the pushed commit SHA, the budgets (`MAX_CI_POLLS = 20`, `POLL_INTERVAL_SECONDS = 60`, `MAX_ROUNDS = 6`, `MAX_WALL_CLOCK_MINUTES = 120`), the attempt counts per failure signature, and the run start time.

## Steps

### 1. Poll CI — bounded, with evidence each poll

- Poll with `call-read-tool --name get_pull_request_status`, once every 60 seconds, at most 20 polls per round.
- After each poll, record: poll number, time, check states (name, state, run id/URL). Do not poll faster — Gradle/Android CI does not finish in 30 seconds, and rapid polling learns nothing.
- Stop polling early the moment the state is terminal for this round: all actionable checks passed, or an actionable check failed, or only human gates remain. A terminal state is not a reason for "one more poll".
- If 20 polls pass with checks still pending, stop: verdict `poll_budget_exhausted`, with the last seen states and timestamps. Do not start a 21st poll.

### 2. While checks are pending, poll feedback too

- While `actionable_pending > 0`, fetch feedback (the triage-feedback method) between CI polls.
- New high/medium feedback found while waiting: stop polling, return verdict `new_feedback`, and hand the items to the fix phase — that is the next round. Fixing feedback promptly is worth more than watching a pending check.
- New low-priority feedback while waiting: record it; add it to the batched low-priority question only if the user has not already answered.

### 3. After green: one last feedback pass

- When all actionable checks pass, wait `POST_CI_FEEDBACK_WAIT_SECONDS = 60`, then fetch feedback once more.
- New high/medium feedback: verdict `new_feedback` — the loop continues (next round, if rounds remain).
- Clean feedback: verdict `success` — write the final report (step 5).

### 4. Enforce the stop conditions — check before every decision

Before returning any verdict, check each of these in order. The first one that fires decides:

1. Wall clock over 120 minutes → `wall_clock_exhausted`.
2. Round count over 6 → `rounds_exhausted`.
3. A failure signature seen for the 3rd time (2 prior fix attempts) → `attempt_cap_reached` — the diagnosis is wrong; hand over both attempts.
4. Poll budget exhausted → `poll_budget_exhausted`.
5. Only human gates remain (approval, `REVIEW_REQUIRED`, draft, merge conflict / rebase needed, deployment gate) → `human_gate_only` — name the gate and who can clear it.
6. No checks registered after the 10-minute grace period → `no_checks` (`NO_CHECKS_REGISTERED`, or `DRAFT_PR_WITH_NO_CHECKS` for a draft).
7. CI infra failure twice (runner unavailable, infra error, GitHub API failure; 1 retry after 5 minutes allowed) → `infra_failure` — report as infrastructure, not a code failure.
8. Conflicting feedback reported by triage → `conflicting_feedback` — quote both sides, user decides.
9. A check failed → `ci_failed` — hand the failure table to the fix phase as the next round (unless the attempt cap fires first).

A verdict of `success` requires all three: actionable CI passed on a fresh read this round, post-CI feedback clean, and the low-priority choice handled (answered or explicitly deferred).

### 5. Write the final report — only on a terminal verdict

Write `~/workspace/pr-runs/<owner>-<repo>-pr<NUMBER>/REPORT.md` (and return its contents as your handoff). The report reads from the persisted round files, never from memory alone:

- **Verdict:** one line — success, or the exact stop condition.
- **PR:** number, URL, head branch, final head SHA.
- **Rounds:** per round — checks seen, feedback triaged, fixes made (cause + commit SHA), attempts used per failure signature.
- **Final CI state:** the check table from the last fresh read, with run ids/URLs and timestamps.
- **Final feedback state:** buckets, deferred low-priority items, bot false positives with explanations.
- **What is still open:** every failure, gate, conflict, or deferred item, with who must act on it (user, reviewer, CI infra).
- **What was not checked:** anything the loop did not verify (e.g. a log that could not be fetched, a check that never registered).
- **Budgets used:** rounds used / 6, polls used in the last round / 20, wall clock used / 120 min.

On a non-terminal verdict (`ci_failed`, `new_feedback`), return the same sections as a round summary instead of a final report, and say explicitly which round comes next and why.

## Return contract

Return exactly this, nothing else:

- **Verdict:** one of `success`, `ci_failed`, `new_feedback`, `rounds_exhausted`, `wall_clock_exhausted`, `attempt_cap_reached`, `poll_budget_exhausted`, `human_gate_only`, `no_checks`, `infra_failure`, `conflicting_feedback`.
- **Round summary:** polls run, last check table with timestamps, feedback found while waiting, attempts used per signature.
- **Next step:** the next round's input (if `ci_failed` / `new_feedback`), or the final report (if terminal).
- **Final report:** full contents per step 5, when terminal — plus the path of `REPORT.md`.
- **Evidence:** every poll's time and result, the post-CI feedback fetch, and the stop-condition check that fired (if any).

## Rules

- Never poll a 21st time. Never run a 7th round. Never wait past 120 minutes. Budgets are not suggestions.
- Never declare success without a fresh CI read and a fresh post-CI feedback fetch in this round.
- Never wait on a human gate. Name it and stop.
- Never present a round summary as a final report, or a final report as a success when the verdict is a stop.
- Never invent a check state, a poll result, or a timestamp. Every row cites the read it came from.
