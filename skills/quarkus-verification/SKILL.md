---
name: quarkus-verification
description: Pre-merge/pre-deploy verification loop for Quarkus projects — build, static analysis, tests with JaCoCo, dependency and container CVE scans, native-image build when shipped, health/config checks, and a load smoke test. Use before a PR, after major refactoring or dependency upgrades, or before deploying a Quarkus service.
---

# Quarkus Verification

Run the gates in cheapest-first order and stop at the first red: there's
no value load-testing code that doesn't compile. Adapt commands to the
project's build tool (Maven/Gradle wrappers) and only run phases that
apply — but say which were skipped and why; silent skips become incidents.

## The loop

1. **Build**: `./mvnw -B verify -DskipTests` (or Gradle equivalent) —
   compilation, annotation processing, augmentation. Build warnings about
   reflection/native config get read, not scrolled past.
2. **Static analysis**: Checkstyle/PMD/SpotBugs/Sonar as configured.
   New findings in changed code block; pre-existing debt gets a ticket,
   not a blanket suppression.
3. **Tests + coverage**: full unit + `@QuarkusTest` suite, integration
   tests against Dev Services/Testcontainers, JaCoCo report checked on
   changed code against the project's threshold.
4. **Security scans**: dependency CVE check (OWASP dependency-check or
   equivalent) and Quarkus extension list reviewed; triage by
   exploitability and reachability, upgrade the platform BOM where fixes
   exist. Container image scanned (Trivy/Grype) if you ship one.
5. **Native image** (only if shipped): build it, run the integration
   tests against the native binary, smoke the endpoints. Reflection/
   resource registration gaps show up here, not in JVM mode. Budget the
   build time; cache it in CI sensibly.
6. **Runtime checks**: start the artifact with production-like config;
   liveness and readiness endpoints behave (readiness fails when a
   dependency is down, liveness doesn't flap); metrics endpoint sane;
   config dump reviewed for wrong-profile values and missing secrets
   (fail-fast on absent required config is a feature — verify it).
7. **Performance smoke**: a short k6 (or equivalent) run against key
   endpoints comparing latency/error rate to the last known baseline.
   A smoke test catches order-of-magnitude regressions; it is not a
   capacity certification.
8. **Docs/config review**: README/runbook/config docs match new behaviour,
   env vars, and endpoints introduced by the change.

## CI shape

Same gates in CI as locally, in the same order, with artifacts archived
(test reports, coverage, scan results, image digest). Fail fast on cheap
gates; run expensive ones (native build, load smoke) on merge/main or
nightly if PR latency demands it — but then they must actually gate
releases. Pin action/tool versions; an unpinned scanner that changes
rules overnight creates mystery red builds.

## Interpreting failures

- Flaky test: quarantine with an owner and a deadline, fix the
  nondeterminism (time, ordering, shared state) — never just re-run
  until green and merge.
- CVE with no fix: document reachability analysis and compensating
  controls, set a review date.
- Coverage drop on changed code: add assertions or justify; don't lower
  the threshold to pass.
- Native-only failure: registration config or a library that needs a
  Quarkus extension — fix properly, don't drop native silently if it's
  the shipped artifact.

## Pitfalls

- Verifying the JVM jar when production runs the native binary/container.
- Health checks that pass while dependencies are down.
- Scans run but findings unread; thresholds edited to make red go away.
- Load smoke against a laptop-grade dataset claiming production readiness.

## Verification gate (report this)

- [ ] Each phase: pass / fail / skipped-with-reason, with command or
      report reference.
- [ ] Artifact verified is the artifact shipped (jar/native/image digest).
- [ ] Findings triaged with owners; no silent suppressions or re-runs.

## Deep reference

Read [`references/deep-patterns.md`](references/deep-patterns.md) for the full detail: decision tables, worked examples, edge cases, pitfalls, and verification steps beyond this summary.
