---
name: writing-plans
description: "Write an implementation plan for a multi-step task, before touching code. Use when you have an approved spec or design doc and need bite-sized tasks with exact files, names and tests. Do NOT use for a one-step task, or before the design is approved - go back to brainstorming first."
---

# Writing Plans (Muse)

Write implementation plans for an engineer who has not seen this codebase or this spec. Assume they write idiomatic code in the project's language once they know the exact interface and the exact test, and that they will make a reasonable choice wherever the plan leaves one open. What they cannot know is what you decided: which files, which names and signatures, which values from the spec, which tests prove each task. Document those. Give them the whole plan as bite-sized tasks. DRY. YAGNI. TDD. Frequent commits.

## Scope check

If the spec covers multiple independent subsystems, it should have been broken into sub-project specs during brainstorming. If it wasn't, suggest breaking this into separate plans — one per subsystem. Each plan should produce working, testable software on its own.

## File structure first

Before defining tasks, map out which files will be created or modified and what each one is responsible for. This is where decomposition decisions get locked in.

- Design units with clear boundaries and well-defined interfaces. Each file should have one clear responsibility.
- You reason best about code you can hold in context at once, and your edits are more reliable when files are focused. Prefer smaller, focused files over large ones that do too much.
- Files that change together should live together. Split by responsibility, not by technical layer.
- In existing codebases, follow established patterns. Don't unilaterally restructure — but if a file you are modifying has grown unwieldy, including a split in the plan is reasonable.

## Task right-sizing

A task is the smallest unit that carries its own test cycle and is worth a fresh reviewer's gate. When drawing task boundaries: fold setup, configuration, scaffolding and documentation steps into the task whose deliverable needs them; split only where a reviewer could meaningfully reject one task while approving its neighbour. Each task ends with an independently testable deliverable.

## Step granularity

Each step is one action with a checkable result:

- "Write the failing test" — step
- "Run it to make sure it fails" — step
- "Implement the minimal code to make the test pass" — step
- "Run the tests and make sure they pass" — step
- "Commit" — step

## Plan document

Write the plan as a file so it survives the session. Save it under the workspace, e.g. `~/workspace/plans/YYYY-MM-DD-<feature-name>.md` (or under the goal's files folder when the work belongs to a goal). Keep the working checklist in `todo.write` as well. Every plan starts with this header:

```markdown
# [Feature Name] Implementation Plan

**Goal:** [One sentence describing what this builds]

**Architecture:** [2-3 sentences about approach]

**Tech Stack:** [Key technologies/libraries]

**Spec:** [path to the spec/design doc this plan implements — the plan argues from the spec, so the spec travels with it]

## Global Constraints

[The spec's project-wide requirements — version floors, dependency limits, naming and copy rules, platform requirements — one line each, with exact values copied verbatim from the spec. Every task's requirements implicitly include this section.]

## Review Focus

[The five input classes or failure modes the spec implies but no task's tests exercise that are most likely to bite a person using this software]

## Tasks

- [ ] Task 1: [what it builds] — files: [exact paths] — test: [the exact test that proves it]
- [ ] Task 2: ...
```

Each task names its exact files, the exact names and signatures, the exact values from the spec, and the exact test. Steps use checkbox syntax for tracking.

## Self-review

Before handing the plan off, review it yourself — a plan with a hole in it costs more than the review:

- Every task names its exact files, names, signatures, and the exact test that proves it. A task that says "implement the feature" with no test is not a task yet.
- No task is secretly three tasks: if a reviewer could reject half of it while approving the other half, split it.
- Global Constraints captured every project-wide rule from the spec, with exact values.
- Review Focus lists failure modes no task's tests exercise — the five most likely to bite a real user.
- No step leaves open a choice the plan should have settled. Where the plan leaves a choice open, it says so on purpose, not by accident.

## Return

Report back: the plan file path, the task list, and any scope decision you made (e.g. split into sub-plans). The next phase (executing-plans or subagent-driven-development) executes this plan — do not start implementing here.
