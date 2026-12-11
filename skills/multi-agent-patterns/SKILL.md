---
name: multi-agent-patterns
description: "Use when a task needs more than one agent and you must choose how those agents coordinate — fan-out/fan-in, pipeline, supervisor, debate, hierarchical, or shared blackboard — or when you must decide whether multiple agents are justified at all. Use when workers disagree, when a fan-out needs merge rules, or when a multi-agent run fails part-way and needs recovery. Do NOT use for the mechanics of one parallel dispatch (use dispatching-parallel-agents), for executing a written implementation plan task by task (use subagent-driven-development), or for a single-agent task that fits in one context."
---

# Multi-Agent Patterns (Muse)

Pick the coordination pattern first, then dispatch. A pattern is a topology
plus merge rules plus failure handling — never a metaphor. This skill owns the
pattern catalogue and the choice between patterns. It does not own dispatch
mechanics or plan execution; those belong to the skills named in Boundaries.

The original this skill is built from (muratcankoylan, `multi-agent-patterns`,
v2.1.0) describes LangGraph, AutoGen, and CrewAI code. None of those
frameworks exist in Muse. In Muse, a pattern is a shape of `subagent.spawn`
calls plus files on disk. Every pattern below is written in those terms.
The original's `forward_message` tool does not exist in Muse either; the
Muse fix for the telephone game is different and is stated in the supervisor
pattern: workers write deliverables to files, and the supervisor reads those
files verbatim instead of paraphrasing them.

## When to use

- The task needs 2+ agents and the coordination shape is not yet decided.
- A fan-out needs merge rules: what counts as a conflict, who wins, what is
  verified before the run is called done.
- Workers disagree and the run needs a debate or a weighted verdict with the
  dissent preserved.
- A multi-agent run failed part-way (a worker failed, conflicted, or never
  reported back) and needs recovery, not a restart from zero.
- The task is large enough that one agent's context cannot hold the whole
  job — research across many sources, a document set, a multi-part build.

## When NOT to use

- A single agent can hold the whole task in one context. Run the
  single-agent test in phase 1 first; a task that passes it never spawns.
- One parallel dispatch with independent branches and no pattern question —
  use dispatching-parallel-agents, which owns the independence test, the
  brief contract, and the fan-out caps.
- A written implementation plan executed task by task with a review after
  each task — use subagent-driven-development.
- Parallel research angles with adversarial verification — use deep-research,
  which already runs that shape end to end.
- Choosing which skill handles a task — use skill-router.

## Boundaries — both ways

| Skill | Owns | This skill defers to it for |
|---|---|---|
| dispatching-parallel-agents | One parallel dispatch: independence test, brief contract, fan-out caps (2–6 branches, hard cap 8 per wave), per-branch failure states | Every fan-out/fan-in execution |
| subagent-driven-development | Plan execution: task briefs, per-task review, fix loop (max 5 rounds), integration in dependency order | Any run driven by a written implementation plan |
| deep-research | Research fan-out: angle agents, gap analysis, 3-vote verification, cited synthesis | Research questions needing sourced reports |
| skill-router | Which skill a task routes to | Routing decisions |
| multi-agent-patterns (this skill) | The pattern catalogue, the choice between patterns, merge rules per pattern, debate/consensus rules, cross-pattern failure handling | — |

If a task matches both this skill and one of the above, the other skill runs
the work and this skill supplies only the pattern choice. Never re-implement
the independence test, the brief contract, or the review gate inside a
pattern — call the skill that owns them.

## The pattern catalogue — one line each

Read `references/pattern-catalog.md` for the full entry per pattern
(when, when-not, topology in `subagent.spawn` terms, caps, merge rule,
failure modes, worked shape). Summary:

| Pattern | Shape | Pick it when | Hard cap |
|---|---|---|---|
| Fan-out / fan-in | One orchestrator spawns N workers in one turn, then merges | Branches are independent; the answer is the union of the branches | 6 workers per wave, 8 absolute |
| Pipeline | Worker N+1 starts only after worker N's output passes its stage gate | Each stage transforms the previous stage's output; order is the work | 5 stages; every stage has a gate |
| Supervisor | One supervisor holds the plan, spawns workers, reads their files, synthesises | Decomposition is clear and one agent must hold the whole picture | 3–5 workers per supervisor; a 6th worker means a second supervisor tier |
| Debate | 2–3 agents argue a contested question, then a verdict agent rules with dissent preserved | The question is contested and a single view would be a guess | 3 rounds; 2–3 debaters |
| Hierarchical | Strategy layer → planning layer → execution layer, each a separate agent | The work has real layers of abstraction, not one flat task list | 3 layers; each layer signs off before the next starts |
| Shared blackboard | Workers never message each other; all state lives in files in one run workspace | Workers need shared state without a supervisor bottleneck | One file, one owner; no file has two writers |

## Phases — one subagent per phase

Every phase brief carries WHO, WHY, WHAT (with boundaries), TODAY's date,
and HOW. Sequential phases wait for the previous handoff. Do not poll for
results — results arrive as handoffs; acknowledge the work and wait. A
subagent's "success" report is never evidence on its own — verify the files
on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Select | `skills/select/SKILL.md` | Single-agent test, decision tree, pattern choice with a written justification, budget |
| 2. Design | `skills/design/SKILL.md` | Topology, run workspace and blackboard, briefs, caps, merge rule, failure plan |
| 3. Dispatch | `skills/dispatch/SKILL.md` | Spawn workers per the topology (fan-out in one turn, pipeline/supervisor in order), track every worker's state |
| 4. Merge | `skills/merge/SKILL.md` | Fan-in merge per the pattern's rule, conflict table, verification gate, report |
| 5. Recover | `skills/recover/SKILL.md` | Failed, partial, conflicted, and no-return workers: one narrowed retry, reroute, or honest undone report |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path +
full task context (subagents don't inherit context). Phase 3 is the
exception: fan-out workers spawn in one turn, pipeline and supervisor
workers spawn in dependency order. Phase 5 runs only when a worker ends in
a non-done state; a clean run skips it.

## Run contract — fixed, every run

1. **Workspace first.** Before dispatching anything, create the run
   workspace: `~/workspace/<project>/map/<run-slug>/` with `plan.md` (the
   pattern choice and justification), `ledger.md` (one line per worker:
   state, deliverable path, verification), `briefs/<worker>-brief.md` (one
   per worker), `returns/<worker>-return.md` (one per worker). The ledger
   is the recovery map: after any interruption, trust the ledger over
   recollection. Never re-dispatch a worker whose ledger line says
   `complete`.
2. **No worker spawns workers.** Workers never dispatch helpers or
   reviewers. Coordination is the orchestrator's job. A worker-spawned
   agent counts for nothing — flag it in the ledger if it happens.
3. **Briefs are files, never pasted history.** Hand each worker a brief
   file path, not the whole plan and never accumulated summaries of
   earlier workers. Exact values (numbers, strings, file paths, test
   commands) live only in the brief.
4. **Workers write files; the orchestrator reads files.** A worker's
   deliverable is a file on disk, not a paragraph in its return message.
   The orchestrator merges from the files, never from paraphrases of
   returns. This is the Muse answer to the telephone game: nothing is
   reworded between workers.
5. **Approval before any outward action.** No worker sends an email,
   message, post, purchase, deploy, or push. Approval is the
   orchestrator's job, and only when the task already carries it.
6. **Token discipline.** The pattern choice states a budget before
   dispatch: worker count, wave count, debate rounds, retry count. Count
   the workers before spawning, cap the wave, and stop when the cap is
   hit — never spawn "a few more" past the plan.
7. **Never present a partial run as complete.** Undone workers are listed
   as undone, with the reason and the follow-up.

## Worked examples

**Example 1 — fan-out/fan-in for ShopExample research.** the user asks which
Dhaka neighbourhoods ShopExample should target after example-city. Select runs
the single-agent test: the question needs current data on 5+ areas, so one
context cannot hold it — fan-out/fan-in wins over supervisor (no shared
state needed) and over debate (the question is factual, not contested).
Design writes 5 briefs, one per area, each owning its own evidence file.
Dispatch spawns 5 workers in one turn. Merge dedupes the areas, builds a
conflict table where two workers disagree on an area's delivery density,
and verifies each claim against its evidence file before reporting.

**Example 2 — pipeline for HSC Chemistry packs.** A Day pack needs
syllabus check → Bengali draft → worked examples → self-test questions.
Select picks pipeline: each stage transforms the previous stage's output,
so order is the work. Design sets a stage gate per stage (the draft stage
cannot start until the syllabus stage's topic list is on disk and checked).
Dispatch runs the stages in order, one worker per stage. Merge is the
final stage gate: the pack is complete only when every gate passed.

**Example 3 — debate for a contested ShopExample call.** Should ShopExample
launch medicine before fashion? Two debaters argue each side from the same
evidence file; a verdict agent rules after at most 3 rounds and records
the losing side's strongest point as dissent instead of deleting it. The
run reports the verdict, the dissent, and the evidence each side used.

**Example 4 — must NOT use multiple agents.** the user asks for one Chemistry
formula explained in Bengali. Select runs the single-agent test: one
context holds the question and the answer. No pattern is picked, no worker
spawns. The answer is given directly.

## Rules that never bend

- Never spawn workers before the pattern choice is written in `plan.md`
  with its justification. A dispatch without a pattern is a guess.
- Never let two workers own the same file. File ownership is disjoint by
  construction, checked before dispatch.
- Never merge from a worker's return message. Merge from the files the
  worker wrote; the return message is a pointer to those files.
- Never retry a failed worker endlessly. One narrowed retry, then reroute
  or an honest undone report.
- Never claim a worker's work is done from its report alone. Verify the
  deliverable on disk.
- Never present a partial run as complete. Undone workers are listed as
  undone.
- Never take an outward action (email, message, post, send, purchase,
  deploy) from inside a worker without the approval the task already
  carries.
- No passwords, tokens, or secrets in any brief, return, or skill file.
- No performance number is claimed for any pattern. The original claimed
  multi-agent runs cost "approximately 15x baseline" and supervisors
  perform "approximately 50% worse" before optimisation; those numbers
  arrive without the underlying data in the file, so this skill repeats
  neither as fact. Measure a run against a single-agent baseline when the
  user asks for a number, and budget in explicit worker counts instead.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; one worker per branch, stage,
  or debater per the topology; fan-out workers spawn in one turn.
- `muse.read` / `muse.write` / `muse.exec` — run workspace, briefs,
  ledger, blackboard files; verify worker deliverables on disk.
- `muse.memory_search` — check what is already known before splitting,
  so no worker re-does known work.
- `browser.search` / `browser.open` — research workers use these; copy
  URLs verbatim from tool results, never guess them.
- Artifact tools — write the merged deliverable as a document when the
  user asked for a file.
