# Eval Mechanics (eval-harness reference)

Eval-driven development (EDD) treats evals as the unit tests of AI
development: define expected behaviour **before** implementation,
run evals continuously during development, track regressions with
each change, and measure reliability with pass@k. Activate when
setting up EDD for AI-assisted workflows, defining pass/fail
criteria for agent task completion, measuring agent reliability,
creating regression suites for prompt/agent changes, or benchmarking
across model versions.

## The two eval kinds

Capability evals ask whether the agent can now do something it could
not before:

```markdown
[CAPABILITY EVAL: feature-name]
Task: <what the agent should accomplish>
Success Criteria:
  - [ ] Criterion 1
  - [ ] Criterion 2
  - [ ] Criterion 3
Expected Output: <description of expected result>
```

Regression evals ask whether existing behaviour survived:

```markdown
[REGRESSION EVAL: feature-name]
Baseline: <SHA or checkpoint name>
Tests:
  - existing-test-1: PASS/FAIL
  - existing-test-2: PASS/FAIL
  - existing-test-3: PASS/FAIL
Result: X/Y passed (previously Y/Y)
```

Every change gets both: capability without regression ships breakage
confidently; regression without capability proves only that nothing
got worse. Criteria must be checkable by someone other than the
agent that produced the work — "code is clean" is not a criterion,
"build passes and `handleAuth` is exported" is.

## Graders, in order of preference

### 1. Code-based grader (deterministic)

```bash
grep -q "export function handleAuth" src/auth.ts && echo PASS || echo FAIL
npm test -- --testPathPattern="auth" && echo PASS || echo FAIL
npm run build && echo PASS || echo FAIL
```

Deterministic beats probabilistic: a code grader gives the same
verdict on rerun, costs nothing, and cannot be sweet-talked by the
output it is grading. Push every criterion that *can* be a code
check into one.

### 2. Rule grader

Regex/schema constraints over structured output: JSON validates
against the schema, required fields present, no forbidden patterns,
length within bounds. The middle ground between full code checks
and model judgment — still deterministic, applicable where exact
values vary but shape must not.

### 3. Model-based grader (LLM as judge)

For genuinely open-ended quality:

```markdown
[MODEL GRADER PROMPT]
Judge this change against the task:
1. Does it achieve the stated goal?
2. Is the structure maintainable?
3. Are boundary cases covered?
4. Are failures handled deliberately?
Score: 1-5 (1=poor, 5=excellent)
Reasoning: [explanation]
```

Calibrate the rubric against accepted examples before trusting
scores, record reviewer disagreement, and never let the optimizing
agent's self-score be the acceptance evidence — same blind spots,
now with a number attached. A model grader that has never been
checked against human verdicts is a random number generator with
good prose.

### 4. Human grader

Flag for manual review with the reason and risk level:

```markdown
[HUMAN REVIEW REQUIRED]
Change: <description>
Reason: <why human review is needed>
Risk Level: LOW/MEDIUM/HIGH
```

Never fully automate security checks. Ambiguous outputs, high-risk
changes, and grader disagreements route here by design, not as a
failure of the harness.

## Metrics: pass@k vs pass^k

- **pass@k** — at least one success in k attempts. pass@1 is
  first-attempt (direct) reliability; pass@3 is practical reliability
  under controlled retries. Typical capability target: pass@3 ≥ 0.90.
- **pass^k** — all k trials succeed. pass^3 (three consecutive
  successes) is the stability bar for critical paths; regression
  target on release-critical paths: pass^3 = 1.00.

Report both with their denominators and the failure modes. A pass@3
of 100% built from two timeouts and a success is a different system
from three clean passes, and cost/latency drift belongs beside the
pass rate — chasing pass rates while ignoring cost and latency is
an anti-pattern, as are overfitting prompts to known eval examples,
measuring only happy-path outputs, and letting flaky graders into
release gates.

## Workflow

### 1. Define (before coding)

```markdown
## EVAL DEFINITION: feature-xyz
### Capability Evals
1. Can create new user account
2. Can validate email format
3. Can hash password securely
### Regression Evals
1. Existing login still works
2. Session management unchanged
3. Logout flow intact
### Success Metrics
- pass@3 > 90% for capability evals
- pass^3 = 100% for regression evals
```

Defining evals first forces clear thinking about success criteria
while changing your mind is still free.

### 2. Implement

Write code to pass the defined evals — and only that; scope creep
discovered mid-implementation becomes new evals first, then code.

### 3. Evaluate

Run capability evals, run regression evals (`npm test --
--testPathPattern="existing"` or the project's equivalent), record
PASS/FAIL per case with attempt counts. Run evals frequently during
implementation, not once at the end; keep them fast or they will
not be run at all.

### 4. Report

```markdown
EVAL REPORT: feature-xyz
Capability Evals:
  create-user:    PASS (pass@1)
  validate-email: PASS (pass@2)
  hash-password:  PASS (pass@1)
  Overall:        3/3 passed
Regression Evals:
  login-flow:     PASS
  session-mgmt:   PASS
  logout-flow:    PASS
  Overall:        3/3 passed
Metrics:
  pass@1: 67% (2/3)
  pass@3: 100% (3/3)
Status: READY FOR REVIEW
```

Track pass@k over time to see reliability trends; a single report
is a snapshot, the trend is the signal. Version evals with the code
— evals are first-class artifacts, reviewed like tests.

## Integration points and storage

- Pre-implementation: `/eval define feature-name` creates
  `.claude/evals/feature-name.md`.
- During: `/eval check feature-name` runs current evals, reports status.
- Post: `/eval report feature-name` generates the full report.

```text
.claude/evals/
  feature-xyz.md     # eval definition
  feature-xyz.log    # run history
  baseline.json      # regression baselines
docs/releases/<version>/eval-summary.md   # release snapshot
```

## Worked example: adding authentication

Phase 1, define (~10 min). Capability: register with email/password;
login with valid credentials; invalid credentials rejected with a
proper error; sessions persist across reloads; logout clears the
session. Regression: public routes still accessible; API responses
unchanged; database schema compatible.

Phase 2, implement. Phase 3, evaluate (`/eval check
add-authentication`). Phase 4, report: capability 5/5 (pass@3
100%), regression 3/3 (pass^3 100%), status SHIP IT — or, on any
regression failure, status is blocked regardless of capability
score. That asymmetry is deliberate.

## Local framework utilities and their limits

Where the mechanical utilities ship (`scripts/lib/eval-harness/`,
entry `node scripts/eval-harness.js example`), know exactly what
each proves:

- **Capsule** — hash-linked journal with five lineages and local
  integrity checks.
- **Inspection** — source digests, validated variant paths,
  syntactic warnings.
- **Replay** — declared tools and content-addressed fixtures;
  missing fixtures fail closed; SE3-and-above refused in replay.
  Record mode invokes the registered implementation, so register
  only trusted functions.
- **Receipt** — offline verification of capsule and artifact bytes,
  with named checks.
- **Retrospective preparation** — `node scripts/eval-harness.js
  capsule group <dir> [<dir> ...]` groups 1–100 explicitly selected,
  verified local capsule snapshots from one task family by declared
  harness version. Repeated snapshots count once; conflicting
  identities or invalid capsules reject the whole report. Read-only
  record counting: no new rollouts, scores, or promotion. Use small,
  quiescent capsules. Payloads, directory arguments, and raw
  run/capsule IDs are omitted, but task-family/version labels are
  verbatim and digest references are linkable — review before
  sharing. Operational validation remains pending.

Candidate execution is disabled on every OS because no verified OS
containment backend is implemented: `gate run`, `runGate`,
`runVariant`, direct child launch, and the retired effect preload
refuse with `gate.isolation_required`, and no trust flag or
caller-supplied executor can bypass the refusal. The example records
that refusal and inspects source without executing or scoring it.
Do not present static warnings, a capsule receipt, or successful
utility tests as candidate containment or promotion evidence. A
future gate requires an independently reviewed OS boundary,
protected checker and audit channels, and fatal baseline rejection
(see `docs/architecture/eval-harness-frameworks.md` where present).

## Anti-patterns and verification

- Overfitting prompts to known eval examples (hold out fresh cases;
  once feedback informs tuning, those cases are development evidence).
- Measuring only happy paths; ignoring cost/latency drift; flaky
  graders in release gates; self-grading as acceptance.
- Evals defined after implementation to match whatever was built.
- Thresholds moved after seeing results without rerunning baseline
  and candidate under the revised rules.

Verification gate: evals defined before coding and versioned;
graders deterministic where possible and calibrated where not;
pass@k and pass^k reported with denominators, failures, cost;
regression pass^3 = 1.00 on release-critical paths; human review
retained for security and ambiguity.
