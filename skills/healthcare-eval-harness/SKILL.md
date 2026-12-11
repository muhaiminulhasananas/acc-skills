---
name: healthcare-eval-harness
description: Gate healthcare deployments on patient-safety evaluations — CDSS accuracy, PHI exposure checks, workflow integrity, and access-control tests with hard pass thresholds in CI. Use before releasing EMR/CDSS changes or wiring safety gates into a pipeline.
---

# Healthcare Evaluation Harness

In healthcare software, "tests pass" is not the bar — the bar is that the
specific failures that harm patients or leak records are proven absent on
every release. This harness turns that into an automated gate that blocks
deployment when it fails. It verifies software behavior; it does not
certify clinical correctness, which remains with qualified reviewers.

## Gate categories

| Category | What it proves | Threshold |
|---|---|---|
| CDSS safety | interaction/allergy/dose/score checks fire correctly, including "cannot check" states | 100% of critical cases |
| PHI exposure | no patient data in logs, URLs, error messages, analytics, client storage | zero findings |
| Access control | role/tenant isolation: users see only their facility's patients; unauthorized roles denied | 100% |
| Workflow integrity | signed records immutable, addenda link, audit entries written, critical-result acknowledgment enforced | 100% |
| General quality | unit/integration suite, coverage on clinical modules | agreed floor (e.g. 80%+) |

Critical categories have no partial credit. A 98% pass rate on allergy
checks means the 2% ships to patients. Thresholds below 100% belong only
to general-quality metrics.

## Building the suites

**CDSS cases** come from clinical reviewers as golden scenarios: drug
pairs that must alert at a given severity, pairs that must not, dose
boundaries (below/at/above limit), missing-input cases that must block,
and data-source-failure cases that must fail loud. Test the real engine —
mocking the CDSS in its own safety suite proves nothing.

**PHI checks** combine static and dynamic tests: grep/AST scans for
logging calls that interpolate patient objects, runtime tests that error
responses and log lines contain no identifiers, and browser-storage
assertions after a full workflow run. Use synthetic patients only; real
data in a test environment is itself a compliance incident.

**Access tests** act as each role against another tenant's/facility's
records and assert denial at the API layer, not just hidden UI. Include
direct-object-reference probes: guessing another patient's ID must fail.

**Workflow tests** drive the real flows: sign a note, attempt an edit,
verify rejection and addendum path; place an order with the check service
stubbed down, verify signing is blocked; receive a critical result,
verify escalation without acknowledgment.

## CI integration

- Run critical suites on every merge to main and before any deploy;
  fail the pipeline (bail on first critical failure for a fast signal,
  but always report which case failed).
- Never allow a "skip safety gate" flag on the deploy path. If an
  emergency hotfix must ship, it goes through documented clinical/
  compliance approval with a follow-up full run — the exception is a
  human decision on record, not a pipeline option.
- Pin test data and rule-set versions so failures are reproducible;
  record versions in the report.
- Keep suites fast enough that nobody is tempted to bypass them; split
  slow end-to-end checks into a pre-release stage rather than dropping them.

## Report shape

```
Healthcare eval — 2026-03-27, commit abc1234, ruleset v14
CDSS safety:        142/142  PASS
PHI exposure:         0 findings  PASS
Access control:      58/58  PASS
Workflow integrity:  36/36  PASS
Coverage (clinical): 84%
Verdict: SAFE TO DEPLOY
```

A failing report names the case, expected vs actual, and the patient-
safety implication in one line, so a non-engineer approver can judge it.

## When to run beyond CI

After CDSS rule updates, schema changes touching patient data, auth or
access-control changes, dependency upgrades in clinical modules, and
merge-conflict resolution in any of the above. "It passed last time" is
not evidence about this build.

## Verification gate

- [ ] Critical categories at 100%; any failure blocks deployment automatically
- [ ] Suites exercise the real CDSS engine and real API authorization
- [ ] Only synthetic patient data anywhere in the harness
- [ ] Report records commit, rule-set version, and per-category results
- [ ] No bypass flag exists on the deploy path

## Pitfalls

- Lowering a threshold to make a release pass instead of fixing the case.
- Mocking the component under evaluation, especially CDSS and auth.
- Testing UI hiding instead of API denial for access control.
- Coverage theater: high line coverage with no boundary or failure cases.
- Letting the harness rot — when a production incident occurs, its
  scenario becomes a permanent gate case.
