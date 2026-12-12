---
name: autonomous-loops
description: Choose and build an autonomous agent loop pattern matched to the job — sequential headless pipelines, persistent REPL sessions, parallel spec-driven generation, continuous PR loops with CI gates, cleanup passes, or RFC-driven multi-agent DAGs with merge queues. Use when setting up unattended agent workflows, adding quality gates to loops, or deciding how much orchestration a task actually needs.
---

# Autonomous Loops

"Let the agent loop" covers everything from a four-line shell script to a
multi-agent DAG with a merge queue. Most failures come from picking a
pattern two sizes too big (orchestration overhead eats the benefit) or too
small (no gates, no memory between iterations, runaway cost). Match the
pattern to the job, and never run any loop without exit conditions.

## Universal Rules (Every Pattern)

- **Exit conditions are mandatory:** max runs, max cost, max duration, or
  a completion signal — at least two of these, enforced by the harness.
- **Context bridge:** fresh agent calls remember nothing. State passes via
  files (shared notes, spec, task list) or it doesn't pass at all.
- **Failure feeds forward:** a failed iteration's error context goes into
  the next attempt. Retrying the identical prompt is burning money.
- **Reviewer ≠ author:** quality passes run in a separate context from
  the implementer; self-review ratifies blind spots.
- **Approval boundaries:** loops may prepare (branch, PR, report) freely;
  merging, deploying, publishing, or messaging people follows the rules
  the user set — default to human approval.

## Pattern 1: Sequential Pipeline (Start Here)

Chain headless agent calls, each a focused step with a fresh context:
implement → cleanup → verify → commit. Filesystem state carries context
between steps; `set -e` stops the pipeline on failure.

```bash
#!/usr/bin/env bash
set -euo pipefail
agent -p "Read docs/spec.md. Implement the feature in src/. Write tests."
agent -p "Review the changed files. Remove tests of language/framework
          behavior and redundant defensive checks. Keep business-logic tests."
agent -p "Run build, lint, typecheck, tests. Fix failures. No new features."
```

Variations: route steps to model tiers (deep reasoning for research/review,
fast tier for implementation); pass context via files, not giant prompts;
restrict tools per step (read-only analysis pass, write-capable implement
pass). If you can't make this work interactively, a loop won't save you —
fix the prompts/spec first.

**The cleanup-pass insight:** don't fight agent over-engineering with
negative instructions ("don't write unnecessary tests") — that makes the
model hesitant about *all* testing. Let the implementer be thorough, then
run a separate cleanup pass whose only job is removing slop: tests of the
type system, redundant checks, dead code, debug logging. Separate context,
narrow mandate, tests re-run after.

## Pattern 2: Persistent Session / REPL

A session-aware wrapper that keeps conversation history across calls
(markdown-as-database is fine) for interactive exploration with memory.
Good for: iterative investigation, a standing assistant persona. Bad for:
CI, reproducibility — context grows every turn and results depend on
history. Choose pipelines for scripted automation, REPL for exploration.

## Pattern 3: Parallel Spec-Driven Generation

For generating many variants from a spec (components, content, designs):
an orchestrator reads the spec, scans existing output, and deploys N
sub-agents in waves — each with the full spec, a **unique assigned
direction**, and a **unique iteration number**. Uniqueness comes from
assignment, not from hoping agents differentiate themselves. Batch sizes:
1–5 all at once, larger counts in waves of ~5. Cap total count/cost;
"infinite" mode still needs a budget stop.

## Pattern 4: Continuous PR Loop

For multi-day iterative work: loop { pick next task from shared notes →
implement on a branch/worktree → open PR → wait for CI → on failure, feed
CI logs into a fix attempt (bounded retries) → merge per strategy or hand
to human }. Essentials:

- `SHARED_TASK_NOTES.md` (or equivalent) as cross-iteration memory:
  progress, next steps, reusable discoveries.
- Completion signal the loop can detect (task list empty, marker file) —
  not "the agent feels done".
- Config: max runs/cost/duration, merge strategy, worktree isolation for
  parallel loops, dry-run mode with commits disabled, optional review pass
  per iteration, CI-fix retry cap.

## Pattern 5: RFC-Driven DAG (Only When Earned)

For large features with interdependent units: decompose an RFC/spec into
cohesive work units with explicit dependencies; run each unit through
stages sized by complexity tier (trivial: implement→test; large: research→
plan→implement→test→spec-review + code-review→fix→final review), each
stage in its own context, possibly its own model. Land units through a
merge queue: non-overlapping units in parallel, overlapping units
sequentially with rebase; conflicts evict the unit back with full context
for a re-run, not a blind retry. Persist state so the run is resumable.

Earn this pattern only when: multiple interdependent units, parallel
implementation genuinely needed, merge conflicts likely, spec already
written. Otherwise it's overhead in search of a problem — a sequential
pipeline with tiered models covers most "complex" cases.

## Choosing

| Signal | Pattern |
|---|---|
| Scripted daily steps, CI-style | Sequential pipeline |
| Interactive exploration with memory | Persistent session |
| Many variants from one spec | Parallel generation |
| Multi-day project, CI gates, PRs | Continuous PR loop |
| Large interdependent feature, written RFC | RFC DAG |
| Any implementer step | + separate cleanup pass |
| Any loop at all | + verification gate before commit/merge |

Combine freely: pipeline + cleanup is the common case; PR loop + review
prompt; DAG tiers borrowed into a simple pipeline via model routing.

## Verification Gate

A loop is ready when: exit conditions demonstrably stop it (test with a
tiny cap); a failed iteration's context reaches the next attempt; state
survives a killed process and resumes; cost per iteration is measured;
and the approval boundary for merge/publish is explicit and tested.

## Pitfalls

- Infinite loops with no caps — the classic, still the most expensive.
- No context bridge; each iteration rediscovers the project.
- Negative instructions instead of a cleanup pass.
- Parallel agents editing overlapping files with no merge strategy.
- Author reviewing its own work in the same context.
- Orchestration complexity exceeding the task's value.

## Reference files

Load the reference that matches the sub-task; the main skill above is the map, these carry the depth.

- `references/patterns-1-3.md`
- `references/patterns-4-6-and-choice.md`
- `references/worked-example-and-budgets.md`
