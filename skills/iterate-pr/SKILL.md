---
name: iterate-pr
description: "Use when the user says fix CI on this PR, iterate on this PR until checks pass, address PR feedback, or keep pushing fixes until green: loop fix, push and wait until CI is green and review feedback is addressed, with fixed budgets (max 6 rounds, 2 fix attempts per failure, 20 CI polls) and hard stop conditions. Do NOT use for creating a PR, reviewing unrelated code, merging, rebasing, or waiting on human approval."
---

# Iterate PR (Muse)

Drive one pull request through actionable CI failures and actionable review feedback until it is green and clean — then stop and report. The loop is bounded: fixed budgets, per-failure attempt caps, evidence for every CI claim, and explicit stop conditions. It never loops forever, never waits on a human gate, and never merges.

Grounded in Muse's real tools: the GitHub connector (`/opt/hatch/bin/github`, read tools via `call-read-tool`, writes via `call-tool` with fresh approval each call) and, when a local checkout exists, `git` through `muse.exec`. There are no bundled scripts and no `gh` CLI dependency — the original getsentry skill required `gh` + `uv` + four Python helpers; this version replaces all of them with connector calls and a deterministic method.

## When to use

- The user asks to fix CI on a PR, iterate on a PR until checks pass, address PR review feedback, or keep pushing fixes until green.
- A PR exists (or a branch with a PR) and the work is code fixes, not decisions.
- The user context is the ExampleApp repo (Android/Kotlin, Gradle CI) or any repo Muse can reach through the GitHub connector.

## When NOT to use

- Creating a PR — that is a different job; resolve the PR first, then come back.
- A fresh code review with no PR loop — use `code-review` instead.
- A single CI failure fixed once with no push-and-monitor loop — use `gh-fix-ci` for the one-shot fix; use iterate-pr when the fix must be pushed, polled, and re-fixed until green.
- Building a feature from a spec — use `implement-spec` instead.
- Waiting for human approval, a required review decision, or a merge gate — this skill reports those and stops; it never waits on them.
- Merging, rebasing, or marking a draft ready for review — out of scope unless the user explicitly asks, each as its own decision.

## Budgets — fixed, no exceptions

| Budget | Value | What happens at the limit |
|---|---|---|
| `MAX_ROUNDS` | 6 full fix → push → monitor rounds per run | Stop, report round-by-round state, hand the remaining failures to the user |
| `MAX_FIX_ATTEMPTS_PER_FAILURE` | 2 attempts per distinct failure signature | A 3rd occurrence of the same signature stops the run — same fix tried twice and failed means the diagnosis is wrong, not the code |
| `MAX_CI_POLLS` | 20 polls per round | Stop polling, report the last seen check states with timestamps |
| `POLL_INTERVAL_SECONDS` | 60 (Android/Gradle CI is slow; 30s polling burns calls and learns nothing) | — |
| `CHECK_REGISTRATION_GRACE_MINUTES` | 10 after a push before declaring "no checks" | — |
| `POST_CI_FEEDBACK_WAIT_SECONDS` | 60 after checks go green, then one final feedback fetch | — |
| `MAX_WALL_CLOCK_MINUTES` | 120 per run | Stop wherever the loop is, report state |
| `MAX_INFRA_RETRIES` | 1 retry after 5 minutes for a CI-infra or GitHub API failure | 2nd infra failure stops the run |

A failure signature is the stable identity of a failure: check name + failing test/rule name + the first error line (normalised: strip timestamps, paths, run ids). Two failures with the same signature are the same failure, even on different runs.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. The loop re-enters phases 2–5 each round; phase 1 runs once. A subagent's "success" report is never evidence on its own — verify the files and the connector output on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Resolve PR | `skills/resolve-pr/SKILL.md` | Identify the PR, read draft/review state, detect human gates, confirm connector access — runs once |
| 2. Triage feedback | `skills/triage-feedback/SKILL.md` | Fetch review comments, bucket high/medium/low/bot/resolved, detect conflicting feedback — every round |
| 3. Check CI | `skills/check-ci/SKILL.md` | Fetch check states with evidence (run id, URL, timestamp), classify actionable vs human-gate vs informational — every round |
| 4. Fix and push | `skills/fix-and-push/SKILL.md` | Root-cause each failure, fix, verify locally, commit, push — only when phase 2 or 3 found actionable work |
| 5. Monitor and report | `skills/monitor-report/SKILL.md` | Poll within budget, re-check feedback after green, enforce stop conditions, write the final report |

## The loop

```
resolve-pr (once)
  → triage-feedback ─┐
  → check-ci          │ round (max 6)
  → fix-and-push      │   (only if actionable work exists)
  → monitor-report ───┘   (polls CI, re-checks feedback, decides: next round / success / stop)
```

1. **Resolve once.** Phase 1 returns the PR number, URL, head branch, draft state, review decision, and any human gate already visible. If there is no PR, or only a human gate remains, stop here with the report — do not enter the loop.
2. **Each round: triage, then check, then fix.** Feedback first (a reviewer may have already answered the CI failure), CI second. Fix only what phases 2 and 3 proved is actionable, with a stated cause before every edit.
3. **Push, then monitor.** After a push, phase 5 polls at 60-second intervals (max 20 polls), re-fetches feedback while actionable checks are pending, and fixes new high/medium feedback immediately by re-entering phase 4 — that counts as the next round.
4. **After green: one last feedback pass.** Wait 60 seconds, fetch feedback once more. New high/medium feedback restarts the loop (next round). Clean feedback ends the run as success.
5. **Low-priority feedback is asked about once per run, batched.** The first round that finds low-priority suggestions presents them all in one message with the original's format ("1,3", "all", or "none"). If the user does not answer, proceed with high/medium only and record the lows as deferred — never block the loop waiting for an answer.

## Stop conditions — stop, report, never loop forever

| Condition | Action |
|---|---|
| `MAX_ROUNDS` (6) reached | Stop; report per-round history and the failures still open |
| Same failure signature a 3rd time | Stop; the diagnosis is wrong — report both failed attempts and hand over |
| `MAX_CI_POLLS` (20) or wall clock (120 min) reached | Stop; report last seen check states with timestamps |
| Conflicting review feedback (two reviewers demand opposite changes, or a reviewer contradicts an earlier instruction) | Stop; quote both sides, ask the user to decide — never pick a side silently |
| Only human gates remain (approval, `REVIEW_REQUIRED`, draft, merge conflict / rebase needed, required check that is a deployment/approval gate) | Stop; name the gate and who can clear it |
| No PR exists | Stop; say so |
| No checks registered after the 10-minute grace period (or draft PR with no checks) | Stop; report `NO_CHECKS_REGISTERED` / `DRAFT_PR_WITH_NO_CHECKS` |
| CI infra failure (runner unavailable, infra error, GitHub API failure) twice | Stop; report as infrastructure, not a code failure |
| Feedback is unclear (a comment that cannot be mapped to code, or a bot false positive that cannot be confirmed) | Stop that item; report it as needing a human decision, keep fixing the rest |
| Branch needs rebase / has merge conflicts | Stop; rebasing needs the user's direction — never rebase silently |

Success is all three together: actionable CI passed (fresh evidence, this round), post-CI feedback clean, and the low-priority choice handled (answered or explicitly deferred).

## CI classification — what counts as actionable

| Check state | Actionable? | Action |
|---|---|---|
| Failed test / lint / typecheck / build | Yes | Fix (phase 4) |
| Pending actionable check (test, lint, build, review bot: e.g. CodeQL, Sentry/Seer-style bots) | Yes — wait | Poll; fetch feedback while waiting |
| Pending human gate (approval, `REVIEW_REQUIRED`, deployment/approval workflow) | No | Stop and report the gate |
| Passed | No | — |
| Informational (Codecov, Dependabot notices, coverage comments) | No | Never treat as review feedback or a failure |
| No checks after grace period | No | Stop, report |

Do not wait for approval, draft-state changes, `REVIEW_REQUIRED`, Codecov, or informational bots. Do not wait for a human to merge.

## Evidence rules — never claim what wasn't run or seen

- Every CI claim cites a fresh `get_pull_request_status` read from the current round: check name, state, run id/URL, conclusion, and the time it was read. "CI is green" without that read, in this round, is not a claim — it is a guess.
- Every fix states its cause before editing: "fails because X, affected by Y", traced from the failed log to the source.
- Every push is verified by reading the PR back afterwards (head SHA matches the pushed commit, checks re-registered).
- A failed step never discards the run: return what was seen plus what failed and why — never an empty return, never an invented summary.
- Persist the run: `~/workspace/pr-runs/<owner>-<repo>-pr<NUMBER>/round-<N>.md` with the round's evidence (check states, feedback buckets, fixes, commit SHAs). The final report reads from the persisted evidence, never from memory alone.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; phases 2–5 re-enter each round.
- GitHub connector (`/opt/hatch/bin/github`):
  - Read (no approval): `call-read-tool --name get_pull_request`, `get_pull_request_status`, `get_pull_request_files`, `list_pull_requests`, `search_pull_requests`. Read the connector doc first: `/opt/hatch/connectors/github/CONNECTOR.md`.
  - Write (each call asks for fresh approval — tell the user approval cards will appear for every push/comment): `call-tool` for `push_files` / `create_or_update_file` (when there is no local checkout), `add_reply_to_pull_request_comment`, `update_pull_request_branch`. Never use a write tool without the user having approved that push.
  - Review comments: fetch via `get_pull_request` and the pulls-comments API surface the connector exposes; if a read tool does not expose a comment thread, say so and fetch it through the PR page text — never invent comment contents.
- Local checkout (only when one exists in the workspace): `muse.exec` with `git` for status/diff/commit/push, and the project's own checks (`./gradlew test`, `./gradlew lint` for ExampleApp; the repo's own test/lint commands elsewhere). Local verification runs before every push; a local failure is fixed before pushing, never pushed knowingly broken.
- `muse.exec` — run the local checks, read logs, write the per-round evidence files.
- No `gh` CLI, no `uv`, no bundled scripts. If a step in the original skill names one, use the connector equivalent above.

## Rules that never bend

- Never push a fix that failed local verification. Never push a fix you have not stated the cause for.
- Never merge, never rebase without the user's direction, never mark a draft ready for review unless explicitly asked.
- Never treat Codecov, Dependabot, or informational comments as review feedback or CI failures.
- Never wait on a human gate. Report it and stop.
- Never loop forever: every loop has a budget, and every budget has a stop-and-report action.
- Never claim CI is green, feedback is clean, or a fix is pushed without fresh evidence from this round.
- No passwords or tokens in chat or in skill files, ever. No apps connected, no emails/messages sent, no purchases. Approval before any outward action (a push, a PR comment reply, a branch update) — the connector's approval cards are part of the loop, not a formality to work around.
- Do not edit MEMORY.md. Do not claim a capability Muse doesn't have.

## Worked example

**ExampleApp PR, Gradle test failure.** User: "Fix CI on this PR until it's green." Phase 1 resolves PR #12 on `example-owner/ExampleApp`, not a draft, `reviewDecision: REVIEW_REQUIRED` from one reviewer but checks are failing — the failing checks are actionable, so the loop starts (the review gate alone would stop the run only if nothing actionable remained). Phase 2 finds one high-priority comment (a reviewer flags a null-safety issue in the blocker flow) and one bot comment that is a false positive. Phase 3 shows `testDebugUnitTest` failed, run id cited with timestamp. Phase 4 traces the failure to the same null-safety issue, states the cause, fixes it, runs `./gradlew testDebugUnitTest` locally until it passes, commits `fix: guard null account in blocker flow`, pushes, and verifies the head SHA. Phase 5 polls every 60s; checks go green on poll 4; after a 60-second wait the final feedback fetch is clean and the bot false positive is recorded in the report (not silently replied to). Final report: success, with the round evidence, commit SHA, and the deferred low-priority suggestion listed.

**Example 2 — stop, not loop.** Same PR, but the test fails a 3rd time with the identical signature after two different fixes. Phase 5 stops the run instead of trying a third fix, reports both attempts with their causes and SHAs, and hands the failure to the user as a decision — the diagnosis is wrong, and another loop would only burn budget.
