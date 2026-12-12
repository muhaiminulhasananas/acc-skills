---
name: healthcare-eval-harness
description: Gate healthcare deployments on patient-safety evaluations — CDSS accuracy, PHI exposure checks, workflow integrity, and access-control tests with hard pass thresholds in CI. Use before releasing EMR/CDSS changes or wiring safety gates into a pipeline.
---

# Healthcare Evaluation Harness

In healthcare software, "tests pass" is not the bar — the bar is that the specific failures that harm patients or leak records are proven absent on every release. This harness turns that into an automated gate: a single CRITICAL failure blocks deployment, because patient safety is non-negotiable. It verifies software behaviour; it does not certify clinical correctness, which remains with qualified reviewers.

Run it before any deployment of EMR/EHR applications; after modifying CDSS logic (drug interactions, dose validation, scoring); after changing database schemas that touch patient data; after modifying authentication or access control; during CI/CD pipeline configuration for healthcare apps; and after resolving merge conflicts in clinical modules. "It passed last time" is not evidence about this build.

> Examples use Jest as the reference test runner. Adapt commands for your framework (Vitest, pytest, PHPUnit, …) — the categories and pass thresholds are framework-agnostic.

## The five gates

The harness runs five categories in order. The first three are CRITICAL gates requiring a 100% pass rate; the remaining two are HIGH gates requiring 95%+. Critical categories have no partial credit: 98% on allergy checks means the 2% ships to patients. Each category maps to a test path pattern; CI runs CRITICAL gates with `--bail` (stop on first failure, fast signal) and enforces coverage thresholds with `--coverage --coverageThreshold`.

### 1. CDSS Accuracy — CRITICAL, 100%

All clinical decision support logic: drug interaction pairs in both directions, dose validation rules, clinical scoring against published specs, no false negatives, no silent failures — including "cannot check" states that must fail loud and missing-input cases that must block. Cases come from clinical reviewers as golden scenarios: pairs that must alert at a given severity, pairs that must not, dose boundaries (below/at/above limit). Test the real engine; mocking the CDSS in its own safety suite proves nothing.

```bash
npx jest --testPathPattern='tests/cdss' --bail --ci --coverage
```

### 2. PHI Exposure — CRITICAL, 100%

Protected health information leaks: API error responses, console output, URL parameters, browser storage, cross-facility isolation, unauthenticated access, service-role key absence. Combine static checks (grep/AST scans for logging calls interpolating patient objects, analytics payloads) with dynamic ones (error responses and log lines contain no identifiers; browser-storage assertions after a full workflow run; direct-object-reference probes — guessing another patient's ID must fail at the API layer, not just be hidden in UI). Synthetic patients only; real data in a test environment is itself a compliance incident.

```bash
npx jest --testPathPattern='tests/security/phi' --bail --ci
```

### 3. Data Integrity — CRITICAL, 100%

Clinical data safety: locked/signed encounters are immutable (edits rejected, addenda linked), audit-trail entries written, cascade-delete protection, concurrent-edit handling, no orphaned records, critical-result acknowledgment enforced.

```bash
npx jest --testPathPattern='tests/data-integrity' --bail --ci
```

### 4. Clinical Workflow — HIGH, 95%+

End-to-end flows: encounter lifecycle, template rendering, medication sets, drug/diagnosis search, prescription PDF, red-flag alerts. Because the threshold is a rate rather than all-or-nothing, run with JSON output and compute the pass rate; zero discovered tests is a failure, not a pass:

```bash
tmp_json=$(mktemp)
npx jest --testPathPattern='tests/clinical' --ci --json --outputFile="$tmp_json" || true
total=$(jq '.numTotalTests // 0' "$tmp_json")
passed=$(jq '.numPassedTests // 0' "$tmp_json")
if [ "$total" -eq 0 ]; then
  echo "No clinical tests found" >&2
  exit 1
fi
rate=$(echo "scale=2; $passed * 100 / $total" | bc)
echo "Clinical pass rate: ${rate}% ($passed/$total)"
```

### 5. Integration Compliance — HIGH, 95%+

External systems: HL7 message parsing (v2.x), FHIR validation, lab-result mapping, malformed-message handling (malformed input must be rejected safely, never half-applied). Same rate computation as the clinical gate:

```bash
tmp_json=$(mktemp)
npx jest --testPathPattern='tests/integration' --ci --json --outputFile="$tmp_json" || true
total=$(jq '.numTotalTests // 0' "$tmp_json")
passed=$(jq '.numPassedTests // 0' "$tmp_json")
if [ "$total" -eq 0 ]; then
  echo "No integration tests found" >&2
  exit 1
fi
rate=$(echo "scale=2; $passed * 100 / $total" | bc)
echo "Integration pass rate: ${rate}% ($passed/$total)"
```

## Pass/fail matrix

| Category | Threshold | On failure |
|---|---|---|
| CDSS Accuracy | 100% | **BLOCK deployment** |
| PHI Exposure | 100% | **BLOCK deployment** |
| Data Integrity | 100% | **BLOCK deployment** |
| Clinical Workflow | 95%+ | WARN, allow with review |
| Integration | 95%+ | WARN, allow with review |

Coverage floor for CDSS suites: 80% branches/functions/lines (see CI below) — but coverage is a floor, not the goal; high line coverage with no boundary or failure cases is coverage theatre.

## CI/CD integration

```yaml
name: Healthcare Safety Gate
on: [push, pull_request]

jobs:
  safety-gate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
      - run: npm ci

      # CRITICAL gates — 100% required, bail on first failure
      - name: CDSS Accuracy
        run: npx jest --testPathPattern='tests/cdss' --bail --ci --coverage --coverageThreshold='{"global":{"branches":80,"functions":80,"lines":80}}'

      - name: PHI Exposure Check
        run: npx jest --testPathPattern='tests/security/phi' --bail --ci

      - name: Data Integrity
        run: npx jest --testPathPattern='tests/data-integrity' --bail --ci

      # HIGH gates — 95%+ required, warn below threshold, fail if no tests found
      - name: Clinical Workflows
        run: |
          TMP_JSON=$(mktemp)
          npx jest --testPathPattern='tests/clinical' --ci --json --outputFile="$TMP_JSON" || true
          TOTAL=$(jq '.numTotalTests // 0' "$TMP_JSON")
          PASSED=$(jq '.numPassedTests // 0' "$TMP_JSON")
          if [ "$TOTAL" -eq 0 ]; then
            echo "::error::No clinical tests found"; exit 1
          fi
          RATE=$(echo "scale=2; $PASSED * 100 / $TOTAL" | bc)
          echo "Pass rate: ${RATE}% ($PASSED/$TOTAL)"
          if (( $(echo "$RATE < 95" | bc -l) )); then
            echo "::warning::Clinical pass rate ${RATE}% below 95%"
          fi

      - name: Integration Compliance
        run: |
          TMP_JSON=$(mktemp)
          npx jest --testPathPattern='tests/integration' --ci --json --outputFile="$TMP_JSON" || true
          TOTAL=$(jq '.numTotalTests // 0' "$TMP_JSON")
          PASSED=$(jq '.numPassedTests // 0' "$TMP_JSON")
          if [ "$TOTAL" -eq 0 ]; then
            echo "::error::No integration tests found"; exit 1
          fi
          RATE=$(echo "scale=2; $PASSED * 100 / $TOTAL" | bc)
          echo "Pass rate: ${RATE}% ($PASSED/$TOTAL)"
          if (( $(echo "$RATE < 95" | bc -l) )); then
            echo "::warning::Integration pass rate ${RATE}% below 95%"
          fi
```

Pipeline rules around the YAML:

- Run critical suites on every merge to main and before any deploy; bail gives a fast signal, but always report which case failed.
- Never allow a "skip safety gate" flag on the deploy path. If an emergency hotfix must ship, it goes through documented clinical/compliance approval with a follow-up full run — the exception is a human decision on record, not a pipeline option.
- Pin test data and rule-set versions so failures are reproducible; record versions in the report.
- Keep suites fast enough that nobody is tempted to bypass them; split slow end-to-end checks into a pre-release stage rather than dropping them.

## Local runs and report

All critical gates locally, chained so the first failure stops the run:

```bash
npx jest --testPathPattern='tests/cdss' --bail --ci --coverage && \
npx jest --testPathPattern='tests/security/phi' --bail --ci && \
npx jest --testPathPattern='tests/data-integrity' --bail --ci
```

Checking a HIGH gate's rate directly from the JSON output:

```bash
tmp_json=$(mktemp)
npx jest --testPathPattern='tests/clinical' --ci --json --outputFile="$tmp_json" || true
jq '{
  passed: (.numPassedTests // 0),
  total: (.numTotalTests // 0),
  rate: (if (.numTotalTests // 0) == 0 then 0 else ((.numPassedTests // 0) / (.numTotalTests // 1) * 100) end)
}' "$tmp_json"
# Expected shape: { "passed": 21, "total": 22, "rate": 95.45 }
```

Eval report shape — commit and date in the header, per-category counts, coverage against target, one verdict line. A failing report additionally names the case, expected vs actual, and the patient-safety implication in one line, so a non-engineer approver can judge it:

```text
## Healthcare Eval: 2026-03-27 [commit abc1234]

### Patient Safety: PASS

| Category | Tests | Pass | Fail | Status |
|----------|-------|------|------|--------|
| CDSS Accuracy | 39 | 39 | 0 | PASS |
| PHI Exposure | 8 | 8 | 0 | PASS |
| Data Integrity | 12 | 12 | 0 | PASS |
| Clinical Workflow | 22 | 21 | 1 | 95.5% PASS |
| Integration | 6 | 6 | 0 | PASS |

### Coverage: 84% (target: 80%+)
### Verdict: SAFE TO DEPLOY
```

## Anti-patterns

- Skipping CDSS tests "because they passed last time".
- Setting CRITICAL thresholds below 100%, or lowering any threshold to make a release pass instead of fixing the case.
- Using `--no-bail` on CRITICAL suites (slow, noisy signal) — or bailing without reporting which case failed.
- Mocking the CDSS engine in integration tests; the real logic must be exercised. Same for auth: test API denial, not UI hiding.
- Allowing deployments when the safety gate is red.
- Running CDSS suites without `--coverage`.
- Treating an empty HIGH suite as passing — zero tests found must fail.
- Letting the harness rot: when a production incident occurs, its scenario becomes a permanent gate case.

## Verification gate

- [ ] Three CRITICAL categories at 100% with `--bail`; any failure blocks deployment automatically
- [ ] HIGH categories at 95%+, with zero-test discovery treated as failure
- [ ] Suites exercise the real CDSS engine and real API authorization
- [ ] Only synthetic patient data anywhere in the harness
- [ ] Report records commit, rule-set version, per-category results, and coverage
- [ ] No bypass flag exists on the deploy path
