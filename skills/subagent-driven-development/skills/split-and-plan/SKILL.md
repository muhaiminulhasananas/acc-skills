---
name: split-and-plan
description: "Use at the start of a subagent-driven-development run, before dispatching any implementer: decompose the plan into independent tasks, run the preflight conflict scan, write one brief per task, and set the parallel groups and integration order."
---

# Split & Plan (Subagent-Driven Development, Phase 1)

Your job: turn the plan into dispatchable work. You do no implementation
and no review. You return a task split, one brief file per task, a
preflight table, parallel groups, an integration order, and a ledger —
all as files the orchestrator fans out from.

## What you receive

The plan file path, the spec it points to (if any), the run workspace
path (`~/workspace/<project>/sdd/<plan-slug>/`), and today's date.

## Steps

### 1. Read the plan and the spec, in full

- Read the plan once; note its context, its Global Constraints, and its
  task list. If the plan names a spec, read that too: the spec is the
  binding authority, the plan its argument, conflicts resolve against
  the spec.
- If no spec is reachable, write that in the ledger as a note — rulings
  made without one are provisional. Do not invent a spec.

### 2. Decompose into tasks — MECE, one responsibility each

- Split the plan into tasks that are mutually exclusive and collectively
  exhaustive: no two tasks own the same file range or the same behaviour;
  together they deliver the whole plan.
- One responsibility per task, a named set of files, and done criteria
  you can check without judgment calls (exact test command + expected
  result, files that must change, what must NOT change).
- A task needing more than ~5 files, or a design decision of its own,
  is split again — or flagged as a plan defect with a proposed ruling
  for the orchestrator.
- **Same-shape batching:** several small edits of the same kind across
  files (one-line fix, constant change, field addition) become ONE task
  with one brief listing every file and its change, reviewed as one unit.
  Reserve one-task-per-agent for work needing its own judgment, its own
  tests, or its own review surface.

### 3. Run the independence test — this decides parallel vs sequential

For every pair of tasks, check all three:

1. **Disjoint files:** neither writes a file the other writes or reads
   as input.
2. **No shared interface in flight:** neither defines a signature, data
   shape, API contract, or document structure the other consumes.
3. **No shared state:** no shared fixtures, config, or branch state both
   would commit against.

Tasks passing all three against each other form a **parallel group** and
may dispatch in the same turn. Any failure makes that pair sequential,
in dependency order (producer before consumer). When in doubt, sequence
them. Record the test as a table: one row per pair, pass/fail per
condition, and the resulting groups. A parallel group asserted without
this table is a guess, not a plan.

### 4. Preflight conflict scan — before Task 1

Scan once, writing down what you checked as you check it:

- Tasks that contradict each other or the plan's Global Constraints.
- Anything the plan explicitly mandates that the review rubric treats
  as a defect (a test that asserts nothing, verbatim duplication of a
  logic block).
- For every pair of tasks sharing a file or an interface: one row — the
  two tasks, what one produces against what the other consumes, what you
  found. For every task: one row — whether its own text agrees with
  itself (the tests it specifies against the code it specifies, the
  files it creates against the files it later touches).

Write the table to the ledger. Rule on everything you find before
execution begins — each finding against the plan text that mandates it,
spec as binding authority — and record each ruling in the ledger. If
the scan is clean, say so in one line with the row count. "The scan is
clean" without the rows is not a scan you ran.

### 5. Write one brief per task

Path: `<workspace>/briefs/task-N-brief.md`. Each brief contains exactly:

- **Task:** one line — what to build, and where it fits in the project.
- **Requirements:** the full task text from the plan, with exact values
  verbatim (numbers, strings, signatures, test cases). Exact values
  appear ONLY here, never paraphrased in a dispatch.
- **Files:** files to create/modify, and files that must NOT be touched.
- **Interfaces:** signatures, data shapes, and contracts this task
  consumes (from earlier tasks or the spec) and produces (for later tasks).
- **Done criteria:** the exact test command and expected result, plus
  the observable outcome that proves the task works.
- **Constraints:** global constraints from the plan/spec that bind this
  task, copied verbatim; plus "do not touch other code, do not
  overbuild (YAGNI), follow the plan's file structure".
- **Report path:** `<workspace>/reports/task-N-report.md` — the
  implementer writes its full report there.

Never put the whole plan, session history, or summaries of other tasks
in a brief. A brief is one task, its interfaces, and its constraints.

### 6. Set the integration order

Order tasks for integration (not dispatch): foundations first (shared
types, interfaces, config), then consumers, then the pieces that touch
everything (docs, index pages, wiring). Record the order in the ledger
with one line of reason per task. If a task's review later parks a
finding a later task builds on, that finding is load-bearing — flag it
in the ledger so the orchestrator rules on it before the dependent task
integrates.

### 7. Create the ledger

`<workspace>/progress.md`, first line:
`# SDD ledger — plan: <plan file path>`. Then: the preflight table and
rulings, the task list with parallel groups, and the integration order.
The ledger is the recovery map — after any interruption, tasks with a
`Task <N>: complete` line are DONE and are never re-dispatched; a task
whose last line is a fix round is mid-loop and resumes at the next
round; a ledger whose first line names a different plan is another
plan's progress — leave it alone and start fresh.

## Return contract

Return exactly this, nothing else:

- **tasks[]:** each with `n`, `title`, `brief_path`, `files`, `done_criteria`
  (one line each), `parallel_group`, `integrates_after` (task numbers or "none").
- **parallel_groups[]:** each with `tasks`, and the independence-test rows
  that justify it.
- **preflight:** row count, conflicts found (or "clean"), rulings made.
- **integration_order:** task numbers in order, one line of reason each.
- **ledger_path:** where the ledger lives.
- **plan_defects:** anything the plan leaves unanswerable, or "none" —
  never paper over a gap with a guess.

## Rules

- No implementation, no review, no conclusions about code quality —
  that is the next phases' job.
- A brief missing exact values, files, done criteria, or the report
  path is incomplete — fix it before dispatching.
- If the plan turns out to be a single task, a vague idea, or tightly
  coupled work with no clean split, say so and stop: this skill is the
  wrong tool for it, or the plan needs rework first.
