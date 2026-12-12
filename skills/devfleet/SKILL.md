---
name: devfleet
description: Orchestrate parallel coding agents through a DevFleet-style dispatcher — decompose a project into independent tasks, run agents in isolated git worktrees, monitor progress, and integrate structured reports. Use when several coding tasks can genuinely proceed in parallel without stepping on each other.
---

# DevFleet — Parallel Agent Orchestration

Parallel agents multiply throughput only when tasks are truly independent. This skill is mostly about decomposition and integration discipline; dispatching is the easy part. Each dispatched agent works in its own isolated git worktree with full tooling, so branches — not a shared working tree — are the unit of isolation, and merging is where the bill comes due.

## When this fits, and when it does not

Reach for a fleet when the work decomposes into missions with disjoint file footprints, frozen interfaces between them, and a verification command each mission can run alone. Stay single-agent when tasks share files, a schema, or an unsettled interface; when the codebase is unfamiliar enough that every mission would need the same exploratory answers; or when review capacity, not typing speed, is the bottleneck. Unreviewed parallel output is inventory, not progress.

## Setup

The DevFleet server is a separate project, not bundled with this skill collection. Install and run it from its own repository first: <https://github.com/LEC-AI/claude-devfleet>. Then register the running instance as an MCP server:

```bash
claude mcp add devfleet --transport http http://localhost:18801/mcp
```

Before first use, verify that the process listening on port 18801 really is the DevFleet binary you installed — a localhost MCP endpoint is a trust boundary, and any local process could be squatting on that port (see the collection's SECURITY guidance on localhost MCP servers). Practical checks: confirm the listening PID's executable path matches your install, confirm the server identifies itself as DevFleet on connect, and re-check after any reboot or reinstall, when port ownership may have changed.

## How a run flows

```
"Build a REST API with auth and tests"
  → plan_project(prompt)        project_id + mission DAG
  → show plan, get approval
  → dispatch_mission(M1)        agent spawns in its worktree
  → M1 completes → auto-merge → auto-dispatch M2 (depends_on M1)
  → M2 completes → auto-merge
  → get_report(M2)              files_changed, what_done, errors, next_steps
  → report back to the user
```

The dependency graph is the control structure: root missions (empty `depends_on`) can start immediately, and downstream missions fire when their dependencies complete and merge, provided auto-dispatch is enabled on them.

## Tool reference

| Tool | Purpose |
|---|---|
| `plan_project(prompt)` | AI breaks a description into a project with chained missions |
| `create_project(name, path?, description?)` | Create a project manually; returns `project_id` |
| `create_mission(project_id, title, prompt, depends_on?, auto_dispatch?)` | Add a mission. `depends_on` is a list of mission ID strings, e.g. `["abc-123"]`. Set `auto_dispatch=true` to auto-start when dependencies are met |
| `dispatch_mission(mission_id, model?, max_turns?)` | Start an agent on a mission; optionally pin model and turn budget |
| `cancel_mission(mission_id)` | Stop a running agent |
| `wait_for_mission(mission_id, timeout_seconds?)` | Block until a mission completes (see caution below) |
| `get_mission_status(mission_id)` | Check progress without blocking |
| `get_report(mission_id)` | Read the structured report: files changed, what was tested, errors, next steps |
| `get_dashboard()` | System overview: running agents, stats, recent activity, slot usage |
| `list_projects()` | Browse all projects |
| `list_missions(project_id, status?)` | List missions in a project, optionally filtered by status |

**Caution — `wait_for_mission` blocks** the conversation for up to `timeout_seconds` (default 600). For long missions, poll `get_mission_status` every 30–60 seconds instead, so the user sees progress and can redirect. Reserve blocking waits for short missions where a progress update would be noise.

## Before dispatching: the independence test

For each candidate task, answer in writing: which files will it touch, what does it need from other tasks, and how is its result verified alone? Split by module or feature boundary. Freeze shared interfaces first — types, API contracts, schema — and give any interface change its own first mission that the others depend on. A mission brief must be self-contained: goal, scope boundaries (paths it may touch), context summary, conventions, what not to touch, the acceptance check (tests or command), and the report format expected. Agents cannot ask each other questions mid-flight; ambiguity becomes divergent assumptions that surface as merge conflicts.

## Workflow: plan → dispatch → monitor → report

1. **Plan.** Either `plan_project(prompt="...")`, which returns a `project_id` plus missions with `depends_on` chains and `auto_dispatch=true`, or hand-build with `create_project` + `create_mission`. Cap concurrency at what you can actually review.
2. **Show the plan.** Present mission titles, types, and the dependency chain. Always confirm with the user before dispatching, unless they already said to go ahead.
3. **Dispatch.** Start the root mission(s) — those with empty `depends_on`. The rest auto-dispatch as dependencies complete, because `plan_project` sets `auto_dispatch=true`; in manual mode you must set that flag yourself or missions sit in `draft` forever.
4. **Monitor.** Poll `get_mission_status` per mission or `get_dashboard()` for the whole fleet. Intervene early on stuck or scope-creeping agents; an agent blocked on a decision should report and stop, not improvise around it. Kill and restart a drifting agent rather than letting it finish the wrong thing.
5. **Report.** On completion, `get_report` per mission; share highlights — files changed, tests run, errors, next steps — with mission titles and IDs attached so status is unambiguous.
6. **Integrate sequentially.** Even though completion auto-merges, verify one mission at a time: acceptance check green, full suite green after the merge, report matches the actual diff (spot-check), no out-of-scope files touched.
7. **Retrospective note.** Which splits worked, which collided; feed that into the next decomposition.

## Concurrency

DevFleet runs up to 3 concurrent agents by default, configurable via `DEVFLEET_MAX_AGENTS`. When all slots are full, missions with `auto_dispatch=true` queue in the mission watcher and dispatch automatically as slots free up. Check `get_dashboard()` for current slot usage before bulk-dispatching, and remember shared state beyond the worktree — dev database, ports, caches — needs per-agent namespacing or the tasks should not run concurrently. Raising `DEVFLEET_MAX_AGENTS` past your review capacity or the machine's CPU/memory headroom converts parallelism into contention.

## Worked examples

### Full auto: plan and launch

1. `plan_project(prompt="...")` → plan with missions and dependencies; show it and get approval.
2. Dispatch the first mission (empty `depends_on`).
3. Remaining missions auto-dispatch as dependencies resolve.
4. Report back the project ID and mission count so the user knows what launched.
5. Poll `get_mission_status` / `get_dashboard()` until every mission reaches a terminal state: `completed`, `failed`, or `cancelled`.
6. `get_report` for each terminal mission — summarise successes, call out failures with their errors and next steps.

Fit: well-understood, low-risk work with clean boundaries.

### Manual: step-by-step control

1. `create_project(name="My Project")` → `project_id`.
2. `create_mission(project_id=..., title="...", prompt="...", auto_dispatch=true)` for the root mission → capture `root_mission_id`; then one `create_mission(..., auto_dispatch=true, depends_on=["<root_mission_id>"])` per subsequent task.
3. `dispatch_mission(mission_id=...)` on the first mission to start the chain.
4. `get_report(mission_id=...)` when done.

Fit: you want to author the decomposition yourself — exact prompts, exact DAG — instead of accepting the planner's.

### Sequential with review

1. `create_project(name="...")` → `project_id`.
2. `create_mission(project_id=..., title="Implement feature", prompt="...")` → `impl_mission_id`.
3. `dispatch_mission(mission_id=impl_mission_id)`; poll `get_mission_status` until complete.
4. `get_report(mission_id=impl_mission_id)` and actually review the diff.
5. Only then `create_mission(..., title="Review", prompt="...", depends_on=[impl_mission_id], auto_dispatch=true)` — it auto-starts because the dependency is already met.

Fit: unfamiliar codebases, risky changes, anything where a human gate between implementation and follow-on work is worth the latency. Parallel exploration with merges gated on review per branch is the middle mode.

## Failure handling and edge cases

| Situation | Response |
|---|---|
| Mission `failed` | Read its report before retrying — the error and next-steps fields usually say whether a re-brief, a split, or a manual fix is right. Never blind-retry |
| Merge conflict on auto-merge | Changes remain on the agent's worktree branch for manual resolution; resolve with the mission's intent in mind, then re-run the full suite |
| Mission stuck in `draft` | Almost always a missing `auto_dispatch=true` in manual creation, or an unmet dependency; check `list_missions` and the dependency's status |
| All slots busy, nothing starting | Check `get_dashboard()` slot usage; queued auto-dispatch missions start as slots free — do not dispatch duplicates |
| Circular dependencies | The DAG must stay acyclic; if a cycle was created, cancel and recreate the offending mission with corrected `depends_on` |
| Agent scope-creeping | `cancel_mission`, tighten the brief's path boundaries, re-dispatch; do not let it "finish" out-of-scope work |
| Port 18801 answers but is not DevFleet | Stop; identify the listening process before sending any prompts through it |

## Guardrails

- No agent merges its own work to the main branch outside the dispatcher's auto-merge; integration is verified by the orchestrator.
- Secrets and credentials are never pasted into mission prompts; agents use the same scoped access as any automation.
- Destructive or outward-facing actions — deploys, data deletion, external messages — are outside agent scope unless explicitly authorised per mission.
- Include mission titles and IDs in every status report; "the second one failed" is not a report.

## Verification gate

A run is done when: every mission is in a terminal state, each completed mission's report matches its diff, the full test suite is green on the integrated result, failures have named causes and next steps, and no worktree branch is left holding unmerged changes nobody has accounted for.
