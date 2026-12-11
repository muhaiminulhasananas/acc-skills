---
name: dispatching-parallel-agents
description: "Use when a task splits into 2+ independent subtasks that can run at the same time — parallel research angles, independent bug fixes in different files, separate skill builds, or batch work across unrelated items — and you want to dispatch one agent per subtask in parallel instead of doing them one by one. Do NOT use when subtasks depend on each other's output, edit the same files, share state, or need the full system picture first — run those sequentially instead."
---

# Dispatching Parallel Agents (Muse)

Split one task into independent branches, run one agent per branch at the same time, and merge the results — without ever parallelising work that depends on itself.

The original (obra/superpowers, `dispatching-parallel-agents`) is a short pattern note for fixing unrelated test failures: group by domain, write focused prompts, issue the dispatches in one response, review and integrate. It has no independence test, no fan-out limit, no brief contract, no failure handling, and no verification step — so a bad split silently produces conflicting edits and lost work. This version keeps the original's core principle (one agent per independent domain, dispatched together) and adds the deterministic machinery the original lacks: a four-question independence test, file-ownership rules, a fixed brief contract, fan-out caps, per-branch failure handling, and a merge gate that verifies before anything is called done.

## When to use

- The task has 2+ subtasks and each can be understood and finished without the others' output.
- The subtasks touch disjoint files, disjoint data, or disjoint questions (different research angles, different failing test files, different skills to build, different chapters to write).
- The user asked for batch work across unrelated items (for example, building several skills in one run, or researching several ShopExample angles at once).
- Doing them one by one would waste time and no subtask blocks another.

## When NOT to use

- Any subtask needs another subtask's output first — that is sequential work, not parallel work. Run it in order.
- Two or more subtasks would edit the same file, write to the same database or account, or use the same shared resource.
- Understanding the problem needs the full system state first (exploratory debugging, a failure whose cause is unknown).
- The failures or items look related — fixing one might fix or change the others. Investigate together first, split only after the split is proven independent.
- Only one subtask exists. One agent, no dispatch.

## The independence test — run this before any dispatch

A split is parallel-safe only when all four answers are NO. One YES means sequential, merged, or re-split.

| # | Question | If YES |
|---|---|---|
| 1 | **Shared files?** Would two branches edit, create, or delete the same file or directory? | Merge them into one branch, or re-split along file boundaries. |
| 2 | **Shared state?** Would two branches write to the same database, account, deployment, document, or external service? | Run sequentially, or give each branch its own isolated copy. |
| 3 | **Ordering?** Does branch B need branch A's output, decision, or result to start or to be correct? | Run A first, then B. Never fake independence by guessing A's output. |
| 4 | **Shared understanding?** Does a branch need the whole system picture, or is the cause still unknown? | Investigate together first with a single agent, then split. |

Record the four answers in the dispatch plan. A plan with no independence test is not a plan — it is a guess.

## Phases — one subagent per phase

Every phase brief carries WHO, WHY, WHAT (with boundaries), TODAY's date, and HOW. Sequential phases wait for the previous handoff. Do not poll for results — results arrive as handoffs; acknowledge the work and wait. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Decompose | `skills/decompose/SKILL.md` | Run the independence test, split the task into MECE branches, assign disjoint file ownership, write one self-contained brief per branch |
| 2. Dispatch | `skills/dispatch/SKILL.md` | Fan out with `subagent.spawn` — one spawn per branch, all in the same turn, with caps, briefs, and per-branch tracking |
| 3. Aggregate | `skills/aggregate/SKILL.md` | Collect every branch return, check for conflicts, verify the merged result, handle each failed branch, and report what was and was not done |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phase 2 is the exception: the orchestrator spawns one branch agent per branch, all in the same turn, each briefed with its own branch brief from phase 1.

## Fan-out rules

- **Default fan-out: 2–6 branches.** Fewer than 2 is not a dispatch. More than 6 in one wave is a queue, not a fan-out — split into waves of at most 6.
- **Hard cap: 8 branches per wave.** Never exceed it. If the task has more independent branches, run wave 1, aggregate, then wave 2.
- **One branch, one owner, one job.** A branch owns a disjoint set of files and one clear deliverable. Two branches never own the same file.
- **Small branches beat big branches.** If a branch's brief needs more than one paragraph of scope, split it again or shrink it — a branch that does everything does nothing well.
- **No silent queueing.** If a branch cannot start (blocked, waiting on a dependency, missing input), say so in the dispatch plan instead of spawning it and hoping.

## Branch brief contract — every branch gets all of this

A branch agent inherits nothing from the orchestrator's session. Its brief must be self-contained:

- **WHO:** who the work is for and the relevant context (project, goal, constraints).
- **WHY:** what the result will be used for, in one line.
- **WHAT:** the exact scope — files it owns, files it must not touch, the concrete deliverable, and the definition of done.
- **TODAY:** today's date, so dated claims and deadlines are anchored.
- **HOW:** the tools and method it should use, and the tools it must not use (never invent a tool).
- **RETURN:** the exact return schema it must follow (see phase 3) — what it changed, what it found, what it did not do, and where its evidence lives on disk.

A brief missing any of these is incomplete — fix it before dispatching. Never dispatch a branch with "figure it out" as its scope.

## Failure handling — per branch, never per run

A branch ends in exactly one of these states: **done**, **partial**, **failed**, **conflicted** (its changes clash with another branch), or **no-return** (it never reported back). The run is not finished until every branch has a state and a disposition:

| Branch state | Disposition |
|---|---|
| done | Verify its deliverable on disk, then merge. |
| partial | Keep what is verified, list the unfinished remainder as its own follow-up item — never present partial work as done. |
| failed | Retry once with a narrowed scope and the failure reason in the brief. If it fails again, do it sequentially yourself or report it as undone — never retry endlessly. |
| conflicted | Do not merge either side blindly. Read both changes, pick the correct one (or reconcile them by hand), and record the choice. |
| no-return | Do not assume it finished. Check the files on disk; if nothing verifiable exists, mark it undone and re-dispatch or do it sequentially. |

A failed branch never discards the run. The branches that succeeded stay done; only the failed branch is retried or escalated.

## Merge gate — nothing is done until this passes

After all branches return:

1. **Collect** every branch return against its brief — deliverable present, on disk, matching the scope.
2. **Check conflicts** — did any two branches touch the same file, contradict each other, or duplicate work? Resolve before merging.
3. **Verify the merged result** — run the check that proves the whole thing works together (full test suite, full document read-through, full build), not each branch in isolation.
4. **Spot-check** — read at least one deliverable per branch yourself. Branch agents can make the same systematic error in parallel.
5. **Report** — per branch: state, what changed, what was verified, and what is still undone. Never report the run as complete while any branch is partial, failed, or unverified.

## Worked examples

**Example 1 — independent bug fixes.** Three test files fail after a refactor, with different root causes in different subsystems (abort logic, batch completion, race conditions). Decompose runs the independence test: different files, no shared state, no ordering, causes already localised — all four NO. Three branches, each owning one test file plus the code it exercises, each briefed with the failing test names and the exact error text. All three spawn in one turn. Aggregate verifies each fix, runs the full suite, and reports all three green.

**Example 2 — parallel research angles.** The user asks whether a competitor entering a new city threatens ShopExample. Decompose splits it into independent angles (competitor's plans, competitor's current coverage, ShopExample's exposure in that city, alternatives) — research angles share no files and no ordering. Four branch agents run in parallel, each writing evidence to its own file. Aggregate merges the angles, flags any contradiction between them, and reports the answer with sources.

**Example 3 — batch skill builds.** Twelve missing skills need building, each a standalone skill directory. Decompose confirms the independence test: disjoint directories, no shared files, no ordering between skills. Dispatch runs in waves of at most 6 (two waves of 6). Aggregate verifies each skill on disk (validator + discoverability) before the wave is called done, and a skill that fails validation is retried once, then reported as pending — never counted as built.

**Example 4 — must NOT parallelise.** A checkout flow fails and the cause is unknown; the bug could be in the cart, the payment call, or the confirmation page, and fixing one might change the others. Independence test question 4 is YES (shared understanding, cause unknown). Do not dispatch three agents. One agent investigates the whole flow first; only after the causes are localised and proven independent does a split become safe.

## Rules that never bend

- Never parallelise dependent work. If any independence-test question is YES, the work is sequential until the dependency is removed or resolved.
- Never dispatch a branch without a self-contained brief. A branch agent inherits no context — everything it needs is in its brief.
- Never let two branches own the same file. File ownership is disjoint by construction, checked before dispatch.
- Never claim a branch's work is done from its report alone. Verify the deliverable on disk.
- Never retry a failed branch endlessly. One narrowed retry, then sequential work or an honest undone report.
- Never present a partial run as complete. Undone branches are listed as undone.
- Never take an outward action (email, message, post, send, purchase, deploy) from inside a branch without the approval the task already carries. Approval is the orchestrator's job, not a branch's.
- No passwords, tokens, or secrets in any brief, return, or skill file, ever.
- Token discipline: a fan-out is a budget. Count the branches before spawning, cap the wave, and stop when the cap is hit — never spawn "a few more" past the plan.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; one branch agent per branch in phase 2, all spawned in the same turn.
- `muse.read` / `muse.exec` — verify branch deliverables on disk before merging; check file ownership overlap before dispatch.
- `muse.memory_search` — check what is already known before splitting, so no branch re-does known work.
- `browser.search` / `browser.open` — research branches use these; copy URLs verbatim from tool results, never guess them.
- Artifact tools — write the merged deliverable as a document when the user asked for a file.
