---
name: requesting-receiving-code-review-request
description: Phase 2 of requesting-receiving-code-review — pick the reviewer (fresh-context subagent, human, or PR), dispatch it with the reviewer brief, and return a verdict, never a vague approval.
---

# Request (Requesting & Receiving Code Review, Phase 2)

Get the review from a reviewer who has not seen how the code was written — only what it is and what it should do.

## Inputs

- The completed request brief from phase 1 (`DESCRIPTION`, `PLAN_OR_REQUIREMENTS`, `BASE_SHA`, `HEAD_SHA`, `QUESTIONS`, `OUT_OF_SCOPE`, `CONTEXT`).
- The effort tier from the main skill (quick / standard / strict).

## Steps

1. **Pick the reviewer for the tier.**
   - quick: one fresh-context subagent review, or — only if the user said so — the phase-1 self-check stands alone and this phase records "review skipped by the user".
   - standard: one fresh-context subagent reviewer, briefed with `references/reviewer-brief.md`.
   - strict: subagent review **plus** a human reviewer via PR. Both verdicts are needed before merge; one does not substitute for the other.
2. **Dispatch the subagent reviewer** with `subagent.spawn`, brief = the reviewer-brief file path + the filled request brief. The brief carries the git range, the plan, and the questions — never the session history. The reviewer is told explicitly: do all of this review yourself, never spawn a subagent, never review a second time for a second opinion.
3. **If the review is by a human (PR path):** open the PR only with the user's explicit yes. Show him the exact PR title, body (the request brief, in plain words), and base/head first. The PR body asks the reviewer's questions verbatim — do not paraphrase them away.
4. **Collect the verdict.** The reviewer returns Strengths, Issues (Critical / Important / Minor, each with file:line, what is wrong, why it matters, how to fix), Recommendations, and an Assessment: **Ready to merge? Yes | No | With fixes**, with 1–2 sentences of reasoning. A return with no verdict is incomplete — ask the reviewer for the verdict, do not infer one.
5. **Sanity-check the return before handing it on.** Every issue must cite a file:line the reviewer actually read. An issue with no citation, or a "looks good" with no checks named, goes back to the reviewer once for evidence. After one round, pass on what exists and flag the uncited items as unverified in the handoff.

## Rules

- **Read-only review.** The reviewer must not mutate the working tree, the index, HEAD, or branch state. A different revision is inspected via `git worktree add /tmp/review-[SHA] [SHA]`, never by moving HEAD.
- **The reviewer does not dispatch subagents.** One reviewer, one pass, in its own context. A reviewer spawning reviewers duplicates a seat at full cost and its verdict counts for nothing.
- **Never review your own diff in the same context.** The coordinator never performs the review itself; that is confirmation, not review.
- **The spec is a vision document.** For behaviour the spec is silent on, the reviewer judges by what a reasonable person using the software would expect — a reasonable expectation is a requirement, and the spec's silence is not permission.
- **Declined to judge.** Before the verdict, the reviewer lists every behaviour it considered and set aside as outside the plan, one line each with the reason. Nothing set aside is dropped silently.
- **No verdict, no proceed.** Phase 3 does not start on a review without an Assessment.

## Return

Return to the coordinator:

- `reviewer:` subagent / human / both, and (for a PR) the PR number and URL.
- `verdict:` Yes | No | With fixes, plus the reviewer's reasoning verbatim.
- `strengths:` the reviewer's specific praise (it calibrates the rest).
- `issues:` the full Critical / Important / Minor list, each with file:line, what, why, fix.
- `declined_to_judge:` the reviewer's set-aside list.
- `unverified:` any issue returned without a citation, flagged as such.
