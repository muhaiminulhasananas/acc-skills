---
name: requesting-receiving-code-review
description: "Use when the user wants a code review requested well and the feedback received well — after finishing a task or feature, before merging a PR, or when review comments have landed and need triaging, verifying, and acting on. Covers the author side end to end: make the change reviewable, ask the right questions, triage feedback, fix what holds up, push back on what does not, and close the loop. Do NOT use to perform the review itself (that is code-review) or to mechanically work through PR comment threads (that is gh-address-comments)."
---

# Requesting & Receiving Code Review (Muse)

The author side of code review: request it well, receive it well. Two halves of one loop — a sloppy request wastes the reviewer's time, and blindly implementing feedback wastes the author's. This skill is the merge of obra/superpowers' two separate skills, `requesting-code-review` (SKILL.md + `code-reviewer.md` template) and `receiving-code-review` (SKILL.md), read in full from GitHub on 2026-11-16 and rebuilt as one Muse-native flow.

## Boundaries — read first, they decide the routing

| Job | Skill |
|---|---|
| **Request + receive a review (author side)** — make the change reviewable, ask questions, triage feedback, act, close the loop | **This skill** |
| **Perform a review (reviewer side)** — read a diff and judge it against standards and spec | `code-review` |
| **Mechanically address comments already on an open PR** — classify threads, fix one by one, draft replies, verify nothing skipped | `gh-address-comments` |
| **Hunt bugs in a diff** (null paths, races, off-by-one) | Careful read / systematic-debugging thinking, not this skill |
| **Fix failing CI with no review comments** | `gh-fix-ci` |

If the user only says "review this" with no change ready and no feedback landed, ask which side they mean — author or reviewer — instead of guessing.

## When to use

- After finishing a task, a feature, or a bug fix, before moving on or merging.
- Before merging to `main` — mandatory, never skipped because "it's simple".
- When stuck: a fresh reviewer perspective is a legitimate reason to request a review.
- When review feedback has landed (from a subagent reviewer, a human, or a PR) and needs triaging and acting on.
- Before a refactor, as a baseline check of the code about to change.

## When NOT to use

- To review someone else's code — that is `code-review`.
- To work through PR comment threads mechanically — hand that part to `gh-address-comments` (phase 4 says when).
- When nothing is written yet — write it first (karpathy thinking), then request review.
- A whole codebase has drifted — review one diff at a time, not the repo.

## The loop — one agent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task context (subagents do not inherit context). Phases run in order; a phase's "success" report is never evidence on its own — verify the files and claims on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Prepare | `skills/prepare/SKILL.md` | Scope the change, split it if it is two changes, self-review, commit, write the request brief with the exact questions to answer |
| 2. Request | `skills/request/SKILL.md` | Pick the reviewer (fresh-context subagent, human, or PR), dispatch with the reviewer brief from `references/reviewer-brief.md`, get a verdict |
| 3. Triage | `skills/triage/SKILL.md` | Read all feedback without reacting, classify must-fix / question / nit, verify each item against the codebase, stop and ask on anything unclear |
| 4. Act | `skills/act/SKILL.md` | Fix verified items one at a time in blocking → simple → complex order, test each, record evidence per item; push back with technical reasoning where the reviewer is wrong |
| 5. Close | `skills/close/SKILL.md` | Draft replies for approval, re-request review only when the fix changed the shape of the work, log the lesson so the same feedback does not recur |

## Effort tiers — scale to the change

| Tier | When | Reviewer | Re-request |
|---|---|---|---|
| quick | Small, low-risk change (typo-level fix, single-function change, docs) | One fresh-context subagent review, or a self-check against the prepare checklist when the user says skip the review | No |
| standard | The default: a feature, a task in a multi-task plan, a bug fix with logic changes | Fresh-context subagent review with the full reviewer brief | Only if the fix changed behaviour or structure |
| strict | Merge to `main`, a change touching security, payments, auth, data loss, or the ExampleApp blocker | Subagent review **plus** a human reviewer (PR) — both verdicts needed before merge | Yes, after any must-fix change |

Never run a strict tier on a typo fix. Never present a quick tier as a verified review.

## Rules that never bend

- **Fresh context reviews.** The reviewer gets a precisely crafted brief — description, plan, git range — never the session history. Reviewing your own diff in the same context is confirmation, not review.
- **Verify before implementing.** No feedback item is implemented before it is checked against the codebase. "You're absolutely right!" before checking is forbidden; state the requirement, check it, then act.
- **Unclear means stop.** If any item is unclear, ask about it before implementing anything — items may be related, and partial understanding is wrong implementation. Never implement the clear items and ask about the rest later.
- **One item at a time, test each.** Batch fixes without testing are not fixes. A fix with no evidence (file, lines, verification run) is reported as not done.
- **Push back with technical reasoning, never with defensiveness.** If the reviewer is wrong, show the code or test that proves it. If you pushed back and were wrong, say so factually in one line and move on — no long apology, no defence of the pushback.
- **No silent drops.** Every feedback item ends in exactly one state: `fixed`, `answered`, `pushed-back`, `out-of-scope`, or `blocked — awaiting the user`. An item that appears in triage and nowhere in the close report is a failure of the run.
- **Approval before any outward action.** Opening a PR, posting a reply, resolving a thread, pushing a branch — each needs the user's explicit yes in this run. Show him the exact text first.
- **No secrets, ever.** No passwords or tokens in chat or in skill files. A GitHub token is never pasted, requested, or stored by this skill.
- **Never claim what was not run or seen.** A review verdict, a test result, or a fix is reported only from the actual run output, never from expectation.

## Worked examples

**Example 1 — standard tier, ExampleApp feature.** the user finishes a task adding a prayer-tracking streak badge. Prepare scopes the change (one feature, 3 files), self-reviews, commits, and writes the brief with one question: "Is the streak reset at midnight or after Fajr correct for this logic?" Request dispatches a fresh-context subagent with the reviewer brief; it returns 1 Important (streak resets before Fajr prayer is counted) and 2 Minor. Triage verifies all three against the code — the Important one holds. Act fixes it, tests the streak logic, records evidence. Close drafts the reply, the user approves, no re-request needed (behaviour fix was small and tested).

**Example 2 — feedback that is wrong, handled well.** A reviewer says "remove the legacy API fallback". Triage checks: the build target is older than the API's minimum version, so the fallback is load-bearing. Act pushes back with that technical reasoning and asks the user whether to drop pre-13 support instead. The item ends `pushed-back`, with the code cited — not silently implemented, not silently ignored.

**Example 3 — unclear feedback stops the run.** the user forwards "Fix items 1–6". Triage understands 1, 2, 3, 6 and cannot pin down 4 and 5. It stops and asks about 4 and 5 before any fix is made — it does not implement 1, 2, 3, 6 first and ask later.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; the reviewer in phase 2 is a fresh-context subagent, never the coordinator itself.
- `muse.exec` with `git` — `git rev-parse`, `git diff <base>...HEAD` (three-dot, merge-base), `git log`, `git worktree` for read-only review copies.
- GitHub connector CLI `/opt/hatch/bin/github` — PR reads (`get_pull_request`, `get_pull_request_files`, `list_commits`); writes go through `call-tool` and each asks for fresh approval. `gh` only if `gh auth status` shows logged in; never `gh auth login`, never a token in chat.
- `muse.memory_search` — check whether this feedback (or a past decision behind the code) was already settled; a prior architectural decision outranks a reviewer's guess.
- Artifact tools — write the request brief or the close report as a document when the user asked for a file.

## User context

- **ExampleApp** is the default repo when the user says "my PR" without naming one (verify first, never assume): Android app in Kotlin. Blocking rules are settled — Simple Mode (Accessibility-only) is the default, Strict Mode (local VPN/DNS) is optional, banking/payment apps (bKash, Nagad, bank apps) must keep working — but verify against the actual code and the comment, never from memory alone. The project is considered finished as of 2026-11-15 unless the user returns to it, so a review run here happens only when he explicitly asks.
- **ShopExample** code (Vercel + Supabase stack) follows the same loop; a review before any investor-facing demo is strict tier.
- Report in plain language; Bengali when the user asks in Bengali. Never pad the work, never fake a result.
