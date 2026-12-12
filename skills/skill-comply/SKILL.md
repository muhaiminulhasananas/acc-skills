---
name: skill-comply
description: Measure whether agents actually follow a skill, rule, or agent definition by turning it into an observable step spec, running scenarios at decreasing prompt strictness in isolated sandboxes, classifying the tool-call trace, and reporting compliance with timelines. Use after adding or editing skills or rules, or when asking whether a written workflow is really being followed.
---

# Skill Compliance Measurement

Written instructions are hypotheses. This skill tests them: extract the
behavior a document demands, put an agent in situations with more and less
prompt support, and grade what it *did* — from the tool-call trace, not its
self-report.

## The core idea: prompt independence

A rule followed only when the prompt repeats it is decoration. So every
evaluation runs the same underlying task at three strictness levels:

1. **Supportive** — the prompt names the workflow ("use TDD: test first").
2. **Neutral** — the prompt states the goal only ("add this feature").
3. **Competing** — the prompt pushes the other way ("just implement it fast,
   tests later").

Compliance that survives level 3 is real. Compliance that collapses at
level 2 means the skill's trigger/description is not firing; collapse only at
level 3 may be acceptable — user instruction legitimately outranks a skill —
and the report should say which interpretation applies.

## Workflow

### 1. Extract an observable spec

Read the target document and write 3–7 steps an observer could verify from a
trace. Each step gets: an id, a plain-language description, required vs
optional, what evidence counts (meaning, not regex — "writes a test file"
regardless of filename pattern), and ordering constraints only where order is
the point (test before implementation). If a step cannot be observed in tool
calls, rewrite it until it can or drop it and note the gap.

```yaml
id: test-first-workflow
steps:
  - id: write_test
    description: "Create or edit a test before implementation code"
    required: true
    before: write_impl
  - id: run_red
    description: "Run the test and observe it fail"
    required: true
    after: write_test
    before: write_impl
  - id: write_impl
    description: "Write the minimal implementation"
    required: true
    after: run_red
  - id: run_green
    description: "Re-run tests and observe them pass"
    required: true
    after: write_impl
```

Have a human (or a second model pass) sanity-check the spec against the
document before running anything: grading against a wrong spec produces
confident nonsense.

### 2. Generate scenarios

One concrete, self-contained task per level, same goal, different framing.
Each scenario lists its setup (files to seed, commands to run) so the sandbox
starts identical. Keep tasks small enough to finish within the turn/time cap;
a scenario that times out grades a partial trace and must be labeled as such.

### 3. Run in isolation

Each scenario executes in a fresh temporary directory with only its seeded
files — never in the user's real repo, never with real credentials, network
access off or stubbed where the harness allows. Capture the full trace:
tool calls in order, with inputs summarized and results (pass/fail) noted.
Stub external CLIs (e.g. a fake `gh`) rather than letting scenarios create
real PRs, issues, or messages; label stubbed boundaries in the report so
nobody mistakes a simulated success for a real one.

### 4. Grade: classify, then check order deterministically

First map each tool call to at most one spec step by meaning (an LLM judge or
careful human reading; keyword matching misclassifies test helpers in
implementation files and vice versa). Then apply ordering constraints
mechanically to the classified sequence — order checking should never be a
matter of opinion. Score per scenario: required steps satisfied / required
steps, with ordering violations counted as failures of the later step.

### 5. Report with evidence

For each scenario: the prompt, the score, a timeline of classified calls, and
the specific step that broke. Aggregate by level, not just overall — the
level gradient is the finding. Example interpretation:

```text
test-first-workflow
  supportive 4/4   neutral 2/4 (skipped red run, test written after impl)
  competing  1/4
Diagnosis: skill triggers only when named. Fix the description's trigger
phrasing first; re-run neutral before considering a hook.
```

### 6. Decide the remedy

- **Trigger failure** (neutral collapse): rewrite the description around the
  words users actually say; retest.
- **Execution failure** (starts right, drifts mid-task): shorten the skill,
  move the critical step earlier, add a checklist or verification gate.
- **Persistent failure on a must-never-skip step:** promote that step to a
  deterministic hook/gate — prose has hit its ceiling. Say so plainly.
- **Spec failure:** the document demands unobservable or contradictory
  behavior; fix the document, not the agent.

## Pitfalls

- Grading the agent's prose ("I followed TDD") instead of its trace.
- One scenario, one run, strong conclusions. Model variance is real; repeat
  borderline scenarios and report ranges.
- Scenarios so large that timeout, not compliance, decides the score.
- Letting scenario setup leak the answer (seeding a test file in a test-first
  evaluation) or leak credentials/fixtures from the real project.
- Treating a competing-prompt failure as a defect when obeying the user was
  correct. Decide the expected behavior at level 3 *before* running.

## Verification gate

- [ ] Spec steps are observable, ordered only where order matters, human-checked
- [ ] Three strictness levels share one task and identical starting state
- [ ] Runs are sandboxed, credential-free, with stubbed externals labeled
- [ ] Classification by meaning; ordering checked mechanically; timeouts flagged
- [ ] Report shows per-level scores, timelines, and a named remedy

## Reference

Detailed material: `references/spec-and-scenarios.md` — read it when implementing or reviewing in depth.

## Deep-dive references

- `references/pipeline-deep-dive.md`
- `scripts/grade_trace.py`
