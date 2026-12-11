---
name: setup
description: "Use at the start of an inline plan execution, before Task 1: create the plan workspace and ledger, read the plan and its spec, build the plan-to-step map with an Expected line and a verification check per step, and scan for conflicts between tasks."
---

# Setup (Executing Plans, Phase 1)

Your job: make the plan executable before any work starts. You do no
implementation. You return a workspace, a ledger, and a step map the
later phases execute from — so that after compaction, a fresh session
can resume from disk alone.

## What you receive

The plan file path (and the spec path it names, if any), plus the user's
context for the work.

## Steps

### 1. Create the workspace and ledger

- Run `scripts/task-start` only when you start Task 1 (it creates the
  workspace then). For Setup itself, create the workspace directly:
  `~/workspace/executions/<plan-slug>/`, where `<plan-slug>` is the plan
  file's basename without extension, lowercased, spaces to hyphens.
  If that directory already holds a ledger whose first line names your
  plan file, this is a RESUME, not a fresh start — read the ledger,
  note which steps are already `verified`, and skip to step 5 below
  (do not rebuild the map; verify the existing map still matches the
  plan file, and note any drift as a Setup ruling).
- Create `<workspace>/progress.md` with the first line exactly:
  `# Execution ledger — plan: <plan file path>`
- A ledger whose first line names a different plan file is another
  plan's progress: leave it alone and start your own workspace, fresh.

### 2. Read the plan and the spec, in full

- Read the plan file once, end to end. Note its context, its Global
  Constraints, and its task list.
- If the plan names a Spec, read that too. The spec is the authority
  the plan argues from; conflicts inside the plan resolve against it.
- A plan with no reachable spec gets one ledger line:
  `Setup: no reachable spec — rulings made without one are provisional.`
- Create one todo per task (one item per task, checked off as each
  completes). Todos are the live view; the ledger is the record.

### 3. Build the plan→step map

Write `<workspace>/step-map.md` — one row per step, in plan order:

| Step | Task | Step text (short) | Expected | Verification | Status |
|---|---|---|---|---|---|
| T1.S1 | 1 | … | … | … | pending |

Rules for the map:

- **Step ID** is `T<task>.S<step>` — stable, used everywhere.
- **Expected** is copied verbatim from the plan. A step with no
  `Expected:` line gets one written now: state the observable outcome
  that proves the step worked, and ledger it as
  `Setup: Ruling: <step> had no Expected line — added "<expected>" — <why this is the right outcome> — <cost if wrong>`.
  A step without an expected outcome cannot be verified, so it cannot
  start — this is not optional.
- **Verification** names the exact check and the evidence it leaves:
  the command to run, the file to read back, the comparison to make.
  Use the evidence table in the main skill (code/tests, file read-back,
  command output, live check, form field check, approval quote). A
  verification of "check it looks right" is not a verification —
  rewrite it until it names something observable.
- **Status** starts as `pending` for every step.
- If the plan is code, confirm the test command for each task and
  record it in the map (it is what `task-done` will run).
- If the plan is non-code (study pack, form, business plan, document),
  the verification is the named check for that step type — file
  read-back, field-by-field check, page seen with URL and date.

### 4. Pre-flight scan — conflicts between tasks

- For every task that consumes what an earlier task produces, add one
  row to `<workspace>/preflight.md`: the two tasks, what one produces
  against what the other consumes, and what you found.
- Tasks that share nothing get no row. A plan whose tasks share
  nothing gets the single line `Pre-flight: no shared interfaces`.
- Rule on each conflict a row surfaces, with the spec as the binding
  authority. Record the ruling beside its row AND as a ledger line:
  `Setup: Ruling: <finding> — <what you decided and why> — <cost if wrong>`.
- Also scan for: steps that contradict the spec, commands that cannot
  work as written, and interfaces an earlier task promises that a later
  task consumes differently. Each is a row and a ruling, not a silent fix.
- Do NOT check each task's own text in detail here — that happens when
  its brief is read in Execute.

### 5. Confirm the stop conditions and budgets

Write them into the ledger header block (after the first line) so a
resumed session sees them without re-reading the skill:

```
Stop conditions: (1) step fails verification twice (2) ambiguity that
changes scope (3) scope creep (4) irreversible/destructive, security-
sensitive, side effect outside the worktree, plan so broken every path
is a guess.
Budgets: max 2 verification attempts per step; 1 completion run per
task (+1 re-run after a fix); exactly 1 fix pass after final review.
Rule: never mark a step done without its verification evidence.
```

### 6. Return

Return to the orchestrator (or, inline, carry forward yourself):

- Workspace path, ledger path, step-map path.
- Task count, step count, steps whose `Expected:` you had to add.
- Pre-flight rows and rulings (or `Pre-flight: no shared interfaces`).
- Whether this is a fresh start or a resume, and if a resume, the
  first unverified step.
- Any step whose verification you could not define — that step does
  not start until its verification exists.

## Rules that never bend

- No implementation in this phase. If you catch yourself doing the
  work, stop — write the map row instead.
- Never invent an `Expected:` line silently. An added expectation is
  always a ledgered ruling.
- Never copy a step's verification from another step. Each step's check
  must match what that step actually produces.
- The workspace and ledger live under `~/workspace/executions/`, never
  inside a git repo (so `git clean -fdx` cannot destroy them) and never
  in another plan's directory.
