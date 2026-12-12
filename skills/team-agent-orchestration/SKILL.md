---
name: team-agent-orchestration
description: "Coordinate several agents working in parallel like a small team: scoped work items with owners, isolated branches or worktrees, visible status, and a merge gate before anything lands. Use for multi-agent fan-out, agent Kanban boards, or merging parallel agent output into one product."
---

# Team Agent Orchestration

Parallel agents fail in predictable ways: two edit the same file, one builds on an assumption another invalidated, and nobody can tell what's actually done. Orchestration is the discipline that prevents those three failures. The orchestrator's job is not to write code — it is to keep work partitioned, visible, and mergeable.

## Partition before you dispatch

Split the goal into work items that touch disjoint surfaces wherever possible: different modules, different layers, or read-only research versus writing. For each item record:

- **Owner** — exactly one agent.
- **Scope** — files/areas it may change, and explicitly what it must not touch.
- **Inputs** — the spec, interfaces, or decisions it can rely on as frozen.
- **Done criteria** — the test, build, or artifact that proves completion.
- **Dependencies** — which other items must land first, if any.

If two items must edit the same file, they are not parallel items. Sequence them, or extract the shared part into an earlier item both depend on.

## Isolation

Each writing agent works on its own branch or worktree, named after the work item (`agent/auth-token-refresh`). No agent commits to the integration branch directly. Read-only agents (research, review, audit) need no branch but also must not edit.

Freeze shared contracts before fan-out: API shapes, schemas, type definitions, file locations. Publish them in the task brief. An agent that discovers the contract is wrong stops and reports; it does not unilaterally change the contract other agents are building against.

## Status board

Maintain one visible board — a markdown table, issue list, or Kanban — with columns: `Queued → Running → Blocked → In review → Merged`. Each card carries owner, branch, scope, and last update. Update it when state changes, not on a timer. A card stuck in Running with no update is a signal to check in, not to dispatch a duplicate.

The control pane (whatever surface the human watches) should answer three questions at a glance: what's running, what's blocked and on whom, and what is waiting for a merge decision.

## Merge gate

Nothing merges on an agent's say-so. Before merging a branch:

1. Its done criteria pass when re-run by the orchestrator or CI — tests, build, lint as applicable.
2. The diff stays inside the declared scope. Out-of-scope changes get split out or sent back, even if they're good.
3. It merges cleanly onto current integration branch; conflicts are resolved by the owning agent (who has the context), not by the orchestrator guessing.
4. Review: a different agent or the human reads the diff for correctness, not just green tests.

Merge in dependency order, re-running the gate after each merge, because item B green against old main may be red against main+A.

## Failure handling

- **Agent blocked:** record the blocker on the card, unblock or reassign; don't let it silently idle or improvise around a frozen contract.
- **Agent wrong:** if output fails the gate twice, shrink the item or take it back — repeated retries on the same brief rarely converge.
- **Scope creep:** an agent finding adjacent work files it as a new card. It does not absorb it.
- **Duplicate work:** if two agents produce overlapping results, keep the one that passes the gate with the smaller diff; archive the other, don't merge both.

## Example shape

Goal: "Add CSV export to reports." Partition: (1) backend endpoint `GET /reports/:id/export` + tests, owner A; (2) export button + download handling in the report page, owner B, contract = endpoint path and content-type frozen up front; (3) docs update, owner C, depends on 1 merging. A and B run in parallel on separate branches; C queues. Gate: A's tests pass, B's component test passes against a mocked endpoint, then merge A, re-run, merge B, then C.

## Verification gate

The orchestration is done when: every card is Merged or explicitly dropped with a reason; the integration branch passes the full verification suite after the last merge; and the final report lists each item, its branch, its evidence, and any contract changes that occurred mid-flight.

## Pitfalls

- Dispatching before contracts are frozen — the most common cause of unmergeable parallel work.
- Letting agents coordinate peer-to-peer in ways the board doesn't show; all state changes go through the board.
- Treating "agent finished" as "work done" without re-running its proof.
- Fan-out wider than the merge capacity: five branches landing at once creates a conflict queue. Stagger.

## Deep reference

### Work-item brief template

```text
ITEM: <id> <title>
OWNER: <agent>            BRANCH: agent/<id>-<slug>
GOAL: one sentence, observable outcome
SCOPE (may change): paths/areas
OUT OF SCOPE: explicit exclusions
FROZEN INPUTS: contracts, schemas, decisions relied on (link)
DONE = <command/artifact> passes/shows <result>
DEPENDS ON: item ids (merged) or none
REPORT BACK: diff summary, evidence output, surprises/blockers
```

A brief missing DONE or OUT OF SCOPE is not ready to dispatch. The brief is the contract; changes to it are orchestrator decisions recorded on the board, not side conversations.

### Partitioning strategies

- **By layer:** API / UI / docs in parallel against a frozen contract. Best when interfaces are stable.
- **By module/feature:** disjoint directories. Best for large codebases with clean boundaries.
- **By phase:** research agents (read-only) → synthesis → implementation agents. Best when the problem is ill-understood; never skip synthesis.
- **By verification:** implementer + independent reviewer/tester agents. Reviewer gets the brief and diff, not the implementer's reasoning — independence catches rationalization.
- **Fan-out/fan-in:** many small identical-shape items (migrate 40 files, audit 12 services) with a template brief; aggregate results mechanically.

Anti-partition: splitting one coherent change across agents by file when the files are tightly coupled (shared types changing). Sequence it or give it to one agent.

### Kanban state machine

`Queued → Running → (Blocked ⇄ Running) → In review → Merged`, plus `Dropped` (with reason) from any state. Transitions recorded with timestamp + actor. WIP limits: cap Running at merge capacity (often 3–4); cap In review at reviewer capacity — queues before review are where parallel work goes to stale. Blocked cards name the blocker and who can unblock; a card blocked >1 cycle gets escalated or re-scoped, not left.

### Control pane contents

Board grouped by state; per card: owner, branch, scope, age in state, last update, evidence link. Plus: integration branch health (last full-suite result), contract-freeze list, merge queue order. The human should be able to answer "what's happening, what's stuck, what needs me" in under a minute. If the pane needs the orchestrator to narrate it, it's a log, not a control pane.

### Branch/worktree mechanics

One worktree per writing agent (`git worktree add ../wt-<item> -b agent/<item>`) so parallel edits never share a working tree. Base branches from current integration head at dispatch; long-running items rebase before review, not continuously. Merge strategy decided up front (squash per item keeps history readable; merge commits preserve checkpoint detail — pick per repo convention). After merge: delete branch + worktree, update board. Unmerged abandoned branches: archive note on card, then delete — branch graveyards hide what's alive.

### Merge gate in detail

1. Evidence re-run: orchestrator/CI runs DONE criteria on the branch as-is.
2. Scope audit: `git diff --stat integration...branch` — every file inside SCOPE or explained.
3. Contract audit: frozen inputs unchanged, or change approved + dependent items notified.
4. Independent review: correctness, tests actually assert behavior, no secrets/debug leftovers.
5. Merge in dependency order; after each merge, integration suite (at least affected areas) re-run before next merge.
6. Post-merge: board updated, branch cleaned, downstream items unblocked explicitly.

Gate failures return the item to Running with specific findings — not vague "needs work."

### Dynamic workflow compatibility

When the harness supports scripted/dynamic workflows (fan-out functions, pipelines), map board states onto workflow stages: each stage = one work item with the same brief fields; pipeline barriers = dependency edges; workflow logs feed the board. Deterministic orchestration code for repeatable shapes (audit sweeps, migrations), agent judgment for partitioning and synthesis. Either way, the board remains the human-visible source of truth; a workflow run nobody can inspect is a black box with good throughput.

### Failure modes catalog

Contract drift mid-flight · scope overlap discovered at merge · agent silently expanding scope · reviewer rubber-stamping green tests · merge queue staleness (branch green against week-old main) · duplicate solutions to same item · orchestrator becoming bottleneck (all decisions through one context — delegate review, automate gate checks) · context loss between sessions (board + briefs must survive orchestrator restart; persist them as files/issues, not chat memory).

### Metrics

Cycle time per item, gate first-pass rate, blocked time, merge conflicts per item, rework rate after review. Use to tune WIP limits and partition size: items consistently failing the gate are too big or briefs too vague; items merging trivially may be too small (overhead-dominated).
