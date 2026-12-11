---
name: check-ci
description: "Use every iterate-pr round, after feedback triage, to fetch PR check states with evidence (run id, URL, timestamp), classify each check as actionable, human-gate, or informational, and assign failure signatures."
---

# Check CI (Iterate PR, Phase 3)

Your job: read the PR's CI state fresh, with evidence, and classify every check. You fix nothing and poll nothing — one read, one classification. You return the CI table the fix and monitor phases work from.

## What you receive

PR identity (owner, repo, number, head SHA) from phase 1, the round number, and the previous rounds' failure signatures (so a recurring failure is recognised as the same failure, not a new one).

## Steps

### 1. Fetch the check state — fresh, this round

- Use `call-read-tool --name get_pull_request_status` on the PR. This is the authoritative read.
- If it returns no checks and the last push was under `CHECK_REGISTRATION_GRACE_MINUTES = 10` ago, say so and return `checks_not_registered_yet` — do not declare failure, do not declare green.
- Record for every check: name, state (`success` / `failure` / `pending` / `cancelled` / `neutral`), conclusion, run id and URL when exposed, description, and the exact time you read it. A check state without a timestamp is stale the moment the next round starts.

### 2. Classify every check

| Check | Class | Meaning |
|---|---|---|
| Failed test, lint, typecheck, build, or review-bot check (e.g. CodeQL, Sentry/Seer-style bots) | `actionable_failed` | Fix (phase 4) |
| Pending test, lint, build, or review-bot check | `actionable_pending` | Wait — poll (phase 5) |
| Pending approval, required-review, deployment, or environment gate | `human_gate` | Not actionable — report, do not wait |
| Passed check | `passed` | — |
| Informational (Codecov, coverage, Dependabot, label bots) in any state | `informational` | Never a failure, never feedback — ignore for the loop, note the count |
| Cancelled / neutral with no failure behind it | `informational` | Note it; only treat as failure if a log shows a real error |

Do not wait for approval, draft-state changes, `REVIEW_REQUIRED`, Codecov, or informational bots. A PR whose only non-passing checks are human gates is a STOP, not a wait.

### 3. Assign failure signatures

For each `actionable_failed` check, build its signature: check name + failing test/rule name + first error line, normalised (strip timestamps, absolute paths, run ids, commit SHAs). Compare against the signatures from previous rounds (in the round files):

- New signature → `first_occurrence`, attempts used: 0.
- Same signature as a previous round → `recurrence`, attempts used: count of prior fix attempts on it. At 2 prior attempts, flag `ATTEMPT_CAP_REACHED` — a third fix attempt on this signature is forbidden; the run must stop and hand over.

Two failures with the same signature are the same failure, even on different runs. Never count a re-run of an unchanged failure as a new failure.

### 4. Fetch failure evidence (read-only)

For each `actionable_failed` check, fetch the failure snippet through the connector's read surface (run/log reads where exposed). Keep the snippet small: the failing assertion/exception/lint rule and the 10–20 lines around it. Do not store full CI logs in the round file — a snippet is enough, and full logs are excluded from what this skill stores.

If the log cannot be fetched through the connector, say exactly that (which check, which read failed) and return the check table anyway — the fix phase can still work from the check name and description, but must say its cause is unconfirmed until the log is seen.

### 5. Persist the round evidence

Append to `~/workspace/pr-runs/<owner>-<repo>-pr<NUMBER>/round-<N>.md`: the full check table with states, run ids/URLs, and read timestamps; the classification; the failure signatures with recurrence counts; and the failure snippets.

## Return contract

Return exactly this, nothing else:

- **Check table:** one row per check — name, state, conclusion, run id/URL, class, time read.
- **Summary counts:** failed, pending, actionable_pending, human_gate_pending, passed, informational.
- **Actionable failures:** each with its signature, recurrence count, `ATTEMPT_CAP_REACHED` flag if set, and its failure snippet.
- **Human gates:** each gate named, with who can clear it, or "none".
- **Verdict:** `fix` (actionable failures exist), `wait` (actionable pending, no failures), `human_gate_only` (stop), `all_passed` (go to post-CI feedback check), `no_checks` (after grace period — stop), or `checks_not_registered_yet`.
- **Evidence:** the tool calls you ran and the time each was read.

## Rules

- Never claim a check passed, failed, or is pending without a fresh read in this round. A previous round's state is history, not current state.
- Never call a human gate "pending CI" — name it as a gate.
- Never treat Codecov, Dependabot, or informational checks as failures.
- Never store full CI logs — snippets only.
- If the status read itself fails (API error, timeout), return that as the verdict (`status_read_failed`) with the error — never a guessed table.
