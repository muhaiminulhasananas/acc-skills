---
name: devfleet
description: Orchestrate parallel coding agents through a DevFleet-style dispatcher — decompose a project into independent tasks, run agents in isolated git worktrees, monitor progress, and integrate structured reports. Use when several coding tasks can genuinely proceed in parallel without stepping on each other.
---

# DevFleet — Parallel Agent Orchestration

Parallel agents multiply throughput only when tasks are truly independent. This skill is mostly about decomposition and integration discipline; dispatching is the easy part.

## Before dispatching: the independence test

For each candidate task, answer: which files will it touch, what does it need from other tasks, and how will its result be verified alone? Tasks sharing files, schema, or an unsettled interface are sequential, however tempting the parallelism. Split by module/feature boundary, freeze shared interfaces first (types, API contracts, schema), and give interface changes their own first task that others wait on.

## Workflow

1. **Plan.** Write the task list with, per task: goal, scope boundaries (paths it may touch), inputs/context, acceptance check (tests/command), and dependencies. Cap concurrency at what you can actually review — unreviewed parallel output is inventory, not progress.
2. **Isolate.** One git worktree + branch per agent. Agents never share a working tree; shared state (dev database, ports, caches) gets per-agent namespacing or the tasks don't run concurrently.
3. **Brief each agent completely.** Self-contained prompt: context summary, exact scope, conventions, what not to touch, how to verify, and the report format. Agents cannot ask each other questions mid-flight; ambiguity becomes divergent assumptions.
4. **Monitor.** Poll status/reports at intervals; intervene on stuck or scope-creeping agents early. A agent blocked on a decision should report and stop, not improvise around it.
5. **Collect structured reports.** Per task: what changed (files), tests run and results, assumptions made, known gaps, follow-ups. Reject "done" without evidence.
6. **Integrate sequentially.** Merge one branch at a time, run the full test suite after each, resolve conflicts with the task's intent in mind. Integration is where parallel work pays or defaults — budget real time for it.
7. **Retrospective note.** Which splits worked, which collided; feed that into the next decomposition.

## Modes

- **Full auto:** plan approved once, dispatch all independent tasks, integrate on completion. Only for well-understood, low-risk work.
- **Manual:** dispatch one, review, dispatch next. Slower, right for unfamiliar codebases.
- **Sequential with review gates:** parallel exploration, but merges gated on human review per branch.

## Guardrails

- No agent merges its own work to the main branch.
- Secrets/credentials are never pasted into agent prompts; agents use the same scoped access as any automation.
- Destructive or outward-facing actions (deploys, data deletion, external messages) are outside agent scope unless explicitly authorised per task.
- Kill and restart a drifting agent rather than letting it "finish" the wrong thing — sunk cost is not a strategy.

## Verification gate

Every merged branch: acceptance check green, full suite green after merge, report matches the actual diff (spot-check), no out-of-scope files touched. Final state: main builds/tests clean with all integrations applied.

## Pitfalls

Parallelising dependent work · vague briefs producing incompatible assumptions · concurrency beyond review capacity · shared mutable state between worktrees · integrating everything at once and debugging the pile.
