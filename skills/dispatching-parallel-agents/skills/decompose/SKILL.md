---
name: decompose
description: "Phase 1 of dispatching-parallel-agents — run the four-question independence test on the task, split it into MECE branches with disjoint file ownership, and write one self-contained brief per branch. Use before any parallel dispatch."
---

# Decompose (Dispatching Parallel Agents, Phase 1)

Your job: decide whether the task can be split at all, and if so, split it cleanly. You dispatch nothing and do no branch work. You return a dispatch plan the orchestrator fans out from.

## What you receive

The user's task as asked, plus any context the orchestrator has (earlier conversation, the user's own records it already checked, today's date).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the task's topic first. The user's own records outrank a web guess — if part of the task is already done or already known, exclude it from the split so no branch re-does it.
- Note anything already known or already done in your return.

### 2. Capture WHO and WHY

- **WHO:** who the work is for and the relevant context — the user's project, goal, and constraints. Pull this from the context you were given; ask only if it changes the split.
- **WHY:** what the merged result will be used for — a decision, a fix, a report, a submission. Record it in one line and carry it into every branch brief.

### 3. List the candidate subtasks

- Break the task into its natural subtasks — one per problem domain, failing file, research angle, item to build, or chapter to write.
- For each candidate, name: its scope in one sentence, the files or data it touches, and what its deliverable would be.
- If the task has only one subtask, stop and say so: this skill is the wrong tool, run it with a single agent.

### 4. Run the independence test — on every pair that could collide

Answer all four questions for the split as a whole. All four must be NO or the split is not parallel-safe.

1. **Shared files?** Would two branches edit, create, or delete the same file or directory? Check the actual file lists — two branches touching the same directory is not automatically a collision, but the same file always is.
2. **Shared state?** Would two branches write to the same database, account, deployment, document, or external service? Reading the same source is fine; writing to the same place is not.
3. **Ordering?** Does any branch need another branch's output, decision, or result to start or to be correct? If branch B would have to guess branch A's output, the answer is YES.
4. **Shared understanding?** Does any branch need the whole system picture, or is the cause still unknown (exploratory debugging, an unlocalised failure)? If yes, the task needs a single investigating agent first.

If any answer is YES, do not force a parallel split. Say which question failed and what to do instead: merge the colliding branches into one, re-split along the collision boundary, run the dependent part sequentially first, or investigate together with one agent before splitting.

### 5. Split MECE and assign file ownership

- **MECE check:** the branches must be mutually exclusive and collectively exhaustive. No two branches cover the same ground; together they cover the whole task. If two branches would do the same work, merge them. If a facet has no branch, add one or name it as out of scope.
- **File ownership:** give every branch a disjoint set of files it owns. Write the ownership list explicitly — a branch may read shared files, but it writes only to files it owns. If two branches must write the same file, the split is wrong; re-split.
- **Size check:** if a branch's scope needs more than one paragraph to describe, split it again or shrink it.

### 6. Set the wave plan

- **Default fan-out: 2–6 branches per wave. Hard cap: 8.** If there are more branches than the cap, order them into waves (wave 1, then aggregate, then wave 2) and say so.
- Name the wave order and, for each wave, which branches it holds. Never leave "the rest" unordered.

### 7. Write one brief per branch

Every brief is self-contained — the branch agent inherits nothing. Each brief carries all six items:

- **WHO:** who the work is for, with the relevant project context.
- **WHY:** what this branch's result will be used for, in one line.
- **WHAT:** exact scope — files it owns, files it must not touch, the concrete deliverable, and the definition of done.
- **TODAY:** today's date.
- **HOW:** the tools and method it should use, and the tools it must not use.
- **RETURN:** the return schema — what it changed (file paths), what it found, what it did not do, and where its evidence lives on disk.

A brief missing any item is incomplete — fix it before returning the plan.

## Return contract

Return exactly this, nothing else:

- **task:** verbatim or lightly normalised.
- **already_known:** what the user's own context already answers or already did (or "nothing").
- **independence_test:** the four questions with a NO/YES answer each, and one line of evidence per answer.
- **verdict:** parallel-safe (with wave plan) or not-parallel (with the failing question and what to do instead).
- **branches[]:** each with `label`, `scope` (one sentence), `owns_files[]`, `must_not_touch[]`, `deliverable`, `definition_of_done`, `brief` (the full self-contained brief text).
- **waves[]:** wave number and the branch labels in it.
- **out_of_scope:** anything the task does not ask for, so branches don't drift into it.

## Rules

- No dispatching, no branch work, no conclusions about the task itself — that is the next phases' job.
- A split with an untested independence claim is not a plan. Test first, split second.
- If the task turns out to be a single subtask, a dependent chain, or an exploratory investigation, say so and stop: this skill is the wrong tool for it.
- Never assign the same file to two branches. Ownership overlap is a failed split, not a detail to sort out later.
