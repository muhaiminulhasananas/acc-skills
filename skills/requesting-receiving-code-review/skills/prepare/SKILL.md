---
name: requesting-receiving-code-review-prepare
description: Phase 1 of requesting-receiving-code-review — scope the change, split it if it is two changes, self-review it, commit it, and write the request brief with the exact questions the reviewer must answer.
---

# Prepare (Requesting & Receiving Code Review, Phase 1)

Make the change reviewable before anyone reviews it. A reviewer handed a sprawling, uncommitted diff with no questions will review the wrong thing.

## Inputs

- The work recently finished: files changed, what it was supposed to do (plan, task text, or issue).
- The repo checkout and its git state.

## Steps

1. **Scope check — one change per review.** List what the diff does. If it contains two unrelated changes (a feature plus a refactor, a fix plus a cleanup), split it: commit them separately and review them separately. A review that mixes two purposes answers neither.
2. **Size check.** Run `git diff --stat` (against the base the reviewer will use). If the diff is over ~400 lines, say so and propose a split — large diffs get skimmed, not reviewed. Do not silently send a 1,000-line diff.
3. **Self-review first.** Read the full diff yourself, once, as if you were the reviewer:
   - Every new function has a reason to exist; dead code and debug prints are removed.
   - Error paths are handled, not swallowed; no secrets or tokens in the diff — if one is present, stop and tell the user immediately, do not send the diff anywhere.
   - Tests exist for the new behaviour and pass (name the command run and its result; a test run you did not run is not a pass).
4. **Commit.** The review range is committed code only: `git rev-parse HEAD` must be the head of the change, and the base must resolve (`git merge-base origin/main HEAD` or `HEAD~N`). Uncommitted work is invisible to the reviewer — if the user expected it reviewed, tell him to commit first, then re-run.
5. **Write the request brief.** Fill in every field; a blank field is a question the reviewer will answer by guessing:
   - `DESCRIPTION` — one paragraph: what was built, in plain words.
   - `PLAN_OR_REQUIREMENTS` — the plan file path, task text, or issue the change implements.
   - `BASE_SHA` / `HEAD_SHA` — the exact range.
   - `QUESTIONS` — the 1–3 specific questions the reviewer must answer (the risky decision, the edge case you are unsure about, the alternative you rejected). No questions means the reviewer reviews everything shallowly; three sharp questions focus the review.
   - `OUT_OF_SCOPE` — what the reviewer should explicitly not judge (a known follow-up, a deliberate shortcut the user approved).
   - `CONTEXT` — the minimum the reviewer needs and nothing more: repo layout pointers, the one prior decision that explains a surprising choice. Never the session history.

## Rules

- Never send a diff containing a secret. Stop, report, and let the user remove it.
- Never guess the base. If the base does not resolve, stop — a review "since somewhere" without the somewhere is not a review.
- Do not start reviewing in this phase. This phase prepares only; judgement belongs to the reviewer in phase 2.

## Return

Return to the coordinator, in a few lines:

- `scope:` one change, or the split proposed (and why).
- `diff_stat:` files changed, lines added/removed.
- `base_sha:` / `head_sha:` the exact range.
- `brief:` the completed request brief (all fields filled).
- `self_review:` what the self-review caught and fixed, and the test command + result.
- `blockers:` anything that stops the review (uncommitted work, secret in diff, oversized diff).
