---
name: code-review
description: "Review the changes since a fixed point (commit, branch, tag, or PR) along two axes: Standards (does the code follow this repo's documented coding standards?) and Spec (does it do what the originating issue or spec asked for?). Both axes run in parallel sub-agents and are reported side by side, never merged. Use when the user asks to review a branch, a PR, work-in-progress changes, or 'review since X'. Do NOT use to hunt bugs in a diff (null paths, races, off-by-one), to review a whole codebase, or to find out why a build session went wrong — see the routing table."
---

# Code Review (Muse)

A two-axis review of the diff between `HEAD` and a fixed point the user names. One axis asks "is it built right?", the other "is it the right thing?" — and a change can pass one and fail the other, so the two reports are never merged or re-ranked.

| Axis | Question | Reads | Reports |
|---|---|---|---|
| Standards | Is it built right? | The repo's documented standards + the smell baseline | Documented breaches (can be hard) and smells (always judgement calls) |
| Spec | Is it the right thing? | The originating issue or spec | Missing/partial requirements, scope creep, requirements implemented wrongly |

## The loop — one agent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Pin | `skills/pinning/SKILL.md` | Resolve the fixed point, capture the diff (local git or PR), fail fast on a bad ref or empty diff |
| 2. Standards | `skills/standards/SKILL.md` | Review against repo standards + the 12-smell baseline |
| 3. Spec | `skills/spec/SKILL.md` | Find the spec, review the diff against it |
| 4. Aggregate | `skills/aggregation/SKILL.md` | Two blocks side by side, worst issue per axis, one-line summary |

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases 2 and 3 run **in parallel** — each axis gets a fresh context so neither sees the other's reasoning. Phase 1 runs first; phase 4 runs last. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## When to use — and what to use instead

- **A diff exists and you want to know if it is built right *and* is the right thing** → this skill.
- **You want bugs hunted in the diff** (null paths, races, off-by-one) → not this skill: use karpathy's verification + systematic-debugging thinking, or a plain careful read; this skill checks standards and spec, not bugs.
- **Nothing is written yet and you want it written well** → karpathy (behaviour rules while writing: think first, keep it simple, surgical changes, verify before claiming).
- **A whole codebase has drifted, not one diff** → not this skill: say so, and review one diff at a time.
- **Something is broken and you don't know why** → superpowers' systematic-debugging.
- **You want to know why a build *session* went wrong** (repeated work, ignored plan, cost) → superpowers' reviewing-a-build. That reviews the session; this reviews the diff.

## Rules that never bend

- **Two axes, never merged.** The report has `## Standards` and `## Spec` blocks. Never re-rank findings across axes, never pick a single overall winner. A passing axis must never hide a failing one.
- **Every finding cites its source.** A Standards finding cites the standards file + rule, or the named smell + quoted hunk. A Spec finding quotes the spec line. No citation, no finding.
- **Fresh context reviews.** The axis agents start with fresh context (that is what `subagent.spawn` gives them). Never review a diff you just authored in the same turn without a fresh read — same context reviewing itself is confirmation, not review.
- **No recursion.** Every axis brief forbids it: "Do not invoke code-review again or spawn additional agents: perform this review directly." (The original's known bug: sub-agents re-invoking the skill fanned out to 50+ agents.)
- **Pin first, fail fast.** A bad ref or an empty diff fails in phase 1, before any reviewer is spawned — never inside two parallel agents.
- **No spec, no invention.** If no spec can be found, the Spec block says "no spec available" instead of inferring requirements from the code.
- **Repo standards override.** A documented repo standard always wins over the smell baseline. Where the repo endorses something the baseline would flag, suppress the smell.
- **One pass is a list of leads, not a loop.** Findings are leads: act on the ones with a cited rule behind them, then stop. Do not re-run until it comes back clean — it never will, because each fix adds new code to review.
- **Uncommitted work is not reviewed.** The three-dot diff excludes staged and working-tree changes. Commit first, then review, then amend or add a fixup.

## Communicating with the user

Explain in plain language, in the user's language. Deliver the two blocks side by side, then the one-line summary (total findings per axis, worst issue within each axis). If the fixed point was not given, ask for it instead of guessing. If no spec was found, say so plainly. Never present a finding's citation you did not check.
