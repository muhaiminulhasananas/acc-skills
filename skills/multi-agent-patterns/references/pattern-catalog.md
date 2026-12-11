# Pattern Catalogue (Multi-Agent Patterns)

One entry per pattern. Each entry states when to pick it, when not to,
the topology in `subagent.spawn` terms, the caps, the merge rule, and the
failure modes. The main skill's decision tree points here; phase 2 copies
the merge rule from here into `plan.md`.

No performance number is claimed for any pattern. The original claimed
multi-agent runs cost "approximately 15x baseline" and unoptimised
supervisors perform "approximately 50% worse"; those numbers arrive
without the underlying data in the file, so they are not repeated here
as fact. Budget in explicit worker counts; measure against a
single-agent baseline when the user asks for a number.

## 1. Fan-out / fan-in

**Pick it when:** branches are independent and the answer is the union
of the branches — parallel research angles, separate chapters, separate
skills to build, separate areas to survey.

**Do not pick it when:** any branch needs another branch's output first
(that is a pipeline), branches would edit the same file, or the branches
share state. Run the independence test from dispatching-parallel-agents
first: shared files, shared state, ordering, shared understanding — one
YES means this pattern does not fit.

**Topology:** one orchestrator spawns N workers in one turn, each with
its own brief and its own evidence file. Workers never message each
other. The orchestrator merges after all returns arrive.

**Caps:** 2–6 workers per wave; hard cap 8 per wave. More branches run
as a second wave after the first wave merges.

**Merge rule:** union the branches, dedupe identical findings, keep the
stronger evidence where two branches overlap. A claim that appears in
two branches with different evidence is a conflict-table row, not a
silent pick.

**Failure modes:** a failed branch never discards the run — the other
branches stay done. A conflicted branch is reconciled by hand from both
files. A no-return branch is checked on disk first; nothing verifiable
means undone.

**Muse shape:** the 122-skill build run is fan-out/fan-in — one worker
per skill directory, disjoint directories, waves of 6, validator plus
discoverability check as the merge gate.

## 2. Pipeline

**Pick it when:** each stage transforms the previous stage's output and
order is the work — research → draft → verify → publish, or syllabus
check → Bengali draft → worked examples → self-test questions.

**Do not pick it when:** stages are independent (that is fan-out), or a
stage's input is not yet defined. A pipeline with a vague stage 1 is a
fan-out wearing a costume.

**Topology:** one worker per stage, spawned in order. Stage N+1 spawns
only after stage N's deliverable is on disk and its stage gate passed.
The stage gate is written in the brief: the exact check, the expected
result, and what blocks the next stage.

**Caps:** 5 stages. A 6th stage means the pipeline was split wrong —
re-split it into a pipeline plus a fan-out, or a hierarchy.

**Merge rule:** the merged result is the last stage's output. Every
earlier stage's gate must have passed; a failed gate stops the pipeline
at that stage instead of passing bad output downstream.

**Failure modes:** error propagation — a bad stage-2 output poisons
stages 3–5. The gate is the defence: validate each stage's output
before the next stage consumes it. A stage that fails twice is re-split
into smaller stages or done sequentially.

**Muse shape:** deep-research runs a pipeline — scoping → angle
research → gap analysis → verification → synthesis → persist — with a
gate between verification and synthesis.

## 3. Supervisor / orchestrator

**Pick it when:** decomposition is clear, one agent must hold the whole
picture, and human oversight matters — a research team with a
researcher, an analyser, a fact-checker, and a writer.

**Do not pick it when:** workers can answer directly without synthesis
(a swarm or fan-out fits better), or the supervisor would only forward
messages (then there is no supervision, only overhead).

**Topology:** one supervisor (the orchestrator) holds the plan and the
ledger. It spawns workers in waves, reads their files, and synthesises.
Workers write deliverables to files; the supervisor never asks a worker
to summarise another worker's file.

**Caps:** 3–5 workers per supervisor. A 6th worker means a second
supervisor tier: a top supervisor coordinates two sub-supervisors, each
with at most 5 workers. Supervisor context grows with worker count —
constrain worker returns to distilled summaries plus file paths, and
checkpoint the supervisor's state to `ledger.md` instead of carrying
full history in context.

**Merge rule:** read worker files verbatim and synthesise without
rewording evidence. Every claim in the synthesis names the worker file
it came from. This replaces the original's `forward_message` tool,
which does not exist in Muse: the fix for the telephone game is files,
not forwarding.

**Failure modes:** supervisor bottleneck (too many workers, context
saturation — add a tier); supervisor failure cascades to all workers
(checkpoint the plan so a fresh supervisor resumes from the ledger);
telephone game (paraphrase loss — prevented by the verbatim-file rule).

## 4. Debate

**Pick it when:** the question is contested and a single view would be
a guess — launch order for ShopExample categories, two architectures for
one feature, a claim with credible evidence on both sides.

**Do not pick it when:** the question is factual with a checkable
answer (verify it instead), or the debaters would share one source and
agree from the start. Debate without disagreement is theatre.

**Topology:** 2–3 debaters spawn in one turn with the same evidence
file. Each debater argues one side and must cite the evidence file.
After the rounds, a verdict agent spawns, reads all debate files, and
rules. The verdict agent never debates — it judges.

**Caps:** 2–3 debaters, 3 rounds. A debate that has not converged after
3 rounds ends with the verdict agent ruling on the strongest evidence,
not with a 4th round.

**Merge rule:** the verdict stands; the losing side's strongest point
is recorded as dissent in the report; neither side's evidence is
deleted. A verdict with no dissent recorded is incomplete.

**Failure modes:** sycophantic convergence — debaters agree to be
agreeable. Counter it by assigning explicit adversarial roles and
requiring each debater to state disagreements before convergence is
allowed. Simple majority voting is banned: a vote counts confidence
and domain expertise, never one-agent-one-vote on a contested claim.

## 5. Hierarchical

**Pick it when:** the work has real layers of abstraction — strategy
(goal definition), planning (task decomposition), execution (atomic
tasks) — and each layer needs its own context structure.

**Do not pick it when:** the work is one flat task list with no layer
boundary. A hierarchy with one real layer is a supervisor with extra
steps.

**Topology:** three layers, top down. The strategy agent writes the
goal file; the planning agent reads it and writes the decomposition;
execution workers read the decomposition and deliver. A lower layer
never spawns before the layer above signed off.

**Caps:** 3 layers. Each layer signs off before the next starts; a
layer without sign-off blocks the layers below it.

**Merge rule:** layer sign-off in order. The merged result is the
execution layer's output checked against the planning layer's
decomposition and the strategy layer's goal. Misalignment between
strategy and execution is a conflict-table row, not a silent drift.

**Failure modes:** strategy–execution misalignment (the plan drifts
from the goal — caught by the sign-off chain); error propagation across
layers (a bad decomposition poisons every execution worker — the
planning sign-off is the gate); coordination overhead between layers
(three layers is the cap for this reason).

**Muse shape:** subagent-driven-development runs a shallow hierarchy —
plan → tasks → review → integration — with a sign-off (review) after
each task.

## 6. Shared blackboard

**Pick it when:** workers need shared state without a supervisor
bottleneck — several workers building one document set, or workers that
each contribute one section of a shared analysis.

**Do not pick it when:** workers need no shared state (fan-out is
cheaper), or shared state changes faster than files can carry it.

**Topology:** no worker messages another worker. All shared state lives
in `blackboard/` in the run workspace. Each blackboard file has exactly
one writer; other workers read it. The orchestrator owns the
blackboard index: which file holds what, who writes it, who reads it.

**Caps:** one file, one owner. No file has two writers. A blackboard
with more than 10 files is re-split — the index is doing the work a
supervisor should do.

**Merge rule:** read the blackboard files in ownership order. A file
written by two workers is a conflict, not a merge — reconcile from
both versions and record the choice. Last-writer-wins is banned: the
later write does not silently overwrite the earlier one.

**Failure modes:** missing shared state (workers duplicate work or
produce inconsistent outputs — the blackboard index is written before
any worker spawns); stale reads (a reader starts before its input file
exists — writers spawn before readers); write conflicts (two writers,
one file — prevented by the one-owner rule).

**Muse shape:** every multi-phase skill in this library uses a
blackboard — briefs, returns, and ledgers on disk — because subagents
inherit no context and files are the only shared state.
