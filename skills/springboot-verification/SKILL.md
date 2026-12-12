---
name: springboot-verification
description: Run a staged verification loop for a Spring Boot service — build, static analysis, unit and Testcontainers tests with coverage, dependency and secret scans, and diff review — ending in a pass/fail readiness report. Use before opening a pull request, after major refactors or dependency upgrades, or ahead of deployment.
---

# Spring Boot Verification Loop

Verification is a pipeline with a verdict, not a pile of command output. Run
stages in order of cheap-and-fatal first, stop early when a stage invalidates
later ones, and finish with a report a reviewer can trust without re-running
anything.

## Stages

### 1. Build

```bash
./mvnw -T 4 clean verify -DskipTests   # or: ./gradlew clean assemble -x test
```

Use the project wrapper so the build tool version is the project's, not the
machine's. A build failure ends the loop: fix it before interpreting any
other signal. Note the JDK and Boot versions in the report when they changed.

### 2. Static analysis and format

Run what the project has configured — SpotBugs, PMD, Checkstyle, Spotless —
rather than inventing a new rule set mid-review:

```bash
./mvnw spotbugs:check pmd:check checkstyle:check
./gradlew checkstyleMain pmdMain spotbugsMain
```

Distinguish new findings in the diff from pre-existing debt; the gate is
"no new violations", with old ones reported separately instead of silently
blocking or silently passing.

### 3. Tests and coverage

```bash
./mvnw test            # unit + slice tests
./mvnw verify          # adds integration tests (Testcontainers) + JaCoCo
./gradlew test jacocoTestReport
```

Report counts (run/passed/failed/skipped — skipped tests are a finding, not
a footnote), the slowest tests, and coverage as lines *and* branches with
the project's threshold. Confirm integration tests ran against real
containers, not a fallback embedded database, and that no test was disabled
to make the run green.

### 4. Security scans

- Dependency CVEs: OWASP Dependency-Check or the project's scanner; triage
  by reachability and severity, record accepted risks with expiry dates.
- Secrets: scan the diff and the tree (gitleaks/trufflehog or equivalent);
  a hit means rotation, not just removal.
- Quick greps for known smells in changed code: wildcard CORS origins,
  `System.out` debugging, exception messages returned to clients, disabled
  CSRF or `permitAll` additions. Each hit gets a human verdict in the report.

### 5. Diff review

```bash
git diff --stat && git diff
```

Read the whole diff. Check: debug logging removed, error handling and status
codes deliberate, transactions and validation present where the change needs
them, config changes documented with their environment implications,
migrations forward-safe, and no unrelated files swept in. Verify the change
does what its description claims — and nothing else it does not mention.

### 6. Smoke the artifact (pre-deploy)

Start the built artifact with production-like configuration, hit health and
one representative endpoint, and confirm startup migrations and shutdown
behave. A green test suite with an artifact that cannot boot is a failed
verification.

## Report shape

```text
VERIFICATION — orders-service @ <commit>
Build:     PASS (Maven wrapper, JDK 21)
Static:    PASS (0 new; 3 pre-existing PMD warnings, unchanged)
Tests:     PASS 412 run, 0 failed, 1 skipped (named below)
Coverage:  84% lines / 76% branches (threshold 80/70)
Security:  PASS (0 critical/high CVEs; secret scan clean)
Diff:      9 files, reviewed; migration V14 forward-only
Smoke:     PASS (health UP, POST /api/orders 201)
Verdict:   READY — with 1 skipped test to re-enable (ticket/link)
```

Every stage gets PASS/FAIL with evidence; "ran the tests" without counts is
not evidence. Failures list the exact command and the first relevant error,
not a wall of log.

## Cadence

Full loop before PR and pre-deploy; a shortened loop (compile + affected
tests + static checks on changed files) during long editing sessions.
Re-run the full loop after dependency upgrades even if code did not change —
the ground moved.

## Pitfalls

- Running tests against a stale build or the wrong profile and trusting green.
- Treating warnings as noise until a real one hides among them; keep the
  baseline clean or explicitly recorded.
- Coverage threshold met by excluding the hard classes.
- Secret scan over the diff only, missing the file added three commits ago.
- Verdict "ready" with skipped tests, accepted CVEs, or smoke failures
  buried in prose — surface them in the verdict line.

## Verification gate

- [ ] Stages run in order; early fatal failures stopped the loop
- [ ] Counts, coverage, and scan results recorded with commands used
- [ ] New vs pre-existing findings distinguished
- [ ] Diff read in full; config and migration implications noted
- [ ] Artifact smoke-tested for pre-deploy runs
- [ ] Verdict states ready/not-ready with every caveat named

## Reference

Detailed material: `references/phase-commands.md` — read it when implementing or reviewing in depth.
