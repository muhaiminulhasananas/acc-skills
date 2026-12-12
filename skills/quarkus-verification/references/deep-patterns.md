# Quarkus verification loop — deep reference

Companion to SKILL.md. The full pre-PR / pre-deploy pipeline: build, static
analysis, tests + coverage, security scanning, native compilation,
performance, health, container, configuration, documentation — with commands
(Maven + Gradle), thresholds, troubleshooting, CI shape, and report format.

Run before opening a PR, after major refactoring or dependency upgrades,
before staging/production deployment, and periodically for native-image
compatibility even if you ship JVM mode today.

## Phase 1 — Build

```bash
./mvnw clean verify -DskipTests        # Maven compile+package sanity
./gradlew clean build -x test          # Gradle equivalent
```
Build passes *without warnings* is the bar — deprecation/unchecked warnings
are tomorrow's breakage; fix or explicitly suppress with a comment. Pin JDK
(21 LTS typical) via toolchain/wrapper so local and CI agree.

## Phase 2 — Static analysis

Checkstyle (style), PMD (code smells), SpotBugs (bug patterns) via Maven
plugins or Gradle equivalents; SonarQube/SonarCloud if configured as the
aggregator. Common findings to address, not suppress: unused imports/
variables, complex methods (high cyclomatic complexity — extract), potential
NPEs, SpotBugs security findings. Gate: no high/medium issues introduced;
pre-existing debt tracked separately (ratchet, do not let the count grow).

## Phase 3 — Tests + coverage

```bash
./mvnw test                             # unit (@QuarkusTest) tests
./mvnw verify                           # + integration tests (failsafe)
./mvnw jacoco:report                    # target/site/jacoco/index.html
./gradlew test jacocoTestReport
```
Categories: unit tests (plain JUnit, fast, no container), Quarkus tests
(`@QuarkusTest`, Dev Services for DB/Kafka), integration tests against the
packaged app (`@QuarkusIntegrationTest`), API tests (REST Assured: status,
body, headers, auth failures). Coverage targets: overall line ≥80%, branch
≥70%, and — more important — uncovered *critical paths* reviewed by name in
the JaCoCo report. Enforce thresholds in the build (JaCoCo check goal /
Gradle verification) so regressions fail CI, excluding generated code.
Coverage is a floor signal, not proof of assertion quality.

## Phase 4 — Security scanning

```bash
./mvnw org.owasp:dependency-check-maven:check   # target/dependency-check-report.html
./mvnw quarkus:list-extensions                  # audit what is installed
./mvnw quarkus:dependency-tree
```
Review CVEs by exploitability, not just score; suppressions expiry-dated and
justified. OWASP ZAP baseline scan against a running instance for API
security (headers, auth, injection probes). Manual checklist: secrets in env
(not code), input validation on all endpoints, authN/authZ configured, CORS
allow-list, security headers, BCrypt passwords, parameterized queries, rate
limiting on public endpoints. (Detail: quarkus-security skill.)

## Phase 5 — Native compilation

```bash
./mvnw package -Dnative                          # GraalVM native executable
./mvnw package -Dnative -Dquarkus.native.container-build=true
./target/<app>-runner & curl localhost:8080/q/health
./mvnw verify -Dnative                           # native integration tests
```
Troubleshooting: reflection failures → register classes for reflection
(`@RegisterForReflection` / reflect-config); missing resources → include via
`quarkus.native.resources.includes`; JNI → register JNI classes; dynamic
proxies/classloading from libraries may need substitutions or a different
extension. Verify startup time (<100ms is the native promise — measure it)
and memory footprint, not just that it builds. If you do not ship native,
still build it periodically: native failures reveal reflection/resource
assumptions that also bite in restricted JVM environments.

## Phase 6 — Performance

Load test with k6 (or JMeter/Gatling): script the critical journeys, ramp to
expected peak + headroom, soak for leaks. Metrics: response time p50/p95/p99
(averages hide pain), throughput req/s, error rate, memory, CPU, GC pauses,
DB pool saturation. Compare against the previous release baseline; a p95
regression > agreed % blocks or needs explicit sign-off. Test with
production-like data volumes — empty-DB benchmarks flatter everyone.

## Phase 7 — Health checks

```bash
curl localhost:8080/q/health/live     # liveness: process up, do not restart-loop
curl localhost:8080/q/health/ready    # readiness: dependencies reachable
curl localhost:8080/q/health          # all checks
curl localhost:8080/q/metrics         # if metrics enabled
```
Liveness must not depend on downstream services (a DB outage would restart
every pod); readiness should. Custom health checks for critical dependencies
with timeouts, so a hung dependency fails fast instead of hanging the probe.

## Phase 8 — Container image

```bash
./mvnw package -Dquarkus.container-image.build=true
# or explicit registry/tag via quarkus.container-image.* properties
docker run --rm -p 8080:8080 <image>   # smoke test the exact artifact
trivy image <image>                    # or: grype <image>
```
Non-root user, minimal base (UBI-minimal/distroless), pinned digests, no
secrets baked in, image scanned for OS + library CVEs, size recorded.
The artifact tested must be the artifact deployed (same digest promoted
through environments).

## Phase 9 — Configuration validation

```bash
curl localhost:8080/q/config           # effective config (dev only exposure)
# list config sources / origins via SmallRye Config tooling
```
Per-environment checklist: database URLs correct per env, secrets
externalized (Vault/env), logging levels appropriate (no DEBUG in prod, no
PII), CORS origins correct, rate limiting configured, monitoring/tracing
enabled, feature flags in intended states. Fail fast at startup on missing
required config — a service that boots misconfigured and fails at first
request is worse than one that refuses to start. Config mapping
(`@ConfigMapping`) with validation gives typed, checked configuration.

## Phase 10 — Documentation review

OpenAPI/Swagger current (`/q/swagger-ui`, generated from annotations —
regenerate and diff), README setup instructions actually work from a clean
checkout, API changes documented with migration guide for breaking changes,
new configuration properties documented with defaults.

## Automated verification script (shape)

```bash
#!/usr/bin/env bash
set -euo pipefail
./mvnw -q clean verify                 # build + tests + coverage gate
./mvnw -q org.owasp:dependency-check-maven:check
./mvnw -q package -Dnative -DskipTests # native builds
echo "verification loop: PASS"
```
Own implementation per project; keep it runnable locally exactly as CI runs
it, so "works on my machine" and CI cannot diverge.

## CI shape (GitHub Actions)

```yaml
steps:
  - uses: actions/checkout@v7
  - uses: actions/setup-java@v4
    with: { distribution: temurin, java-version: '21', cache: maven }
  - run: ./mvnw -B verify                       # build, test, coverage
  - run: ./mvnw -B org.owasp:dependency-check-maven:check
  - uses: actions/upload-artifact@v4
    with: { name: coverage, path: target/site/jacoco }
  # native + container + scan in a later job, gated on the above
```
Cache Maven/Gradle dependencies; run fast phases per PR, expensive phases
(native, load, ZAP) nightly or pre-release with results still blocking
release. Upload reports as artifacts even on failure.

## Final checklist

Code quality: build warning-free, static analysis clean (no new high/medium),
conventions followed, no commented-out code/TODOs in the PR.
Testing: all tests pass, coverage ≥80% line / ≥70% branch, integration tests
with real DB, security tests pass, performance within limits.
Security: no unaddressed dependency vulnerabilities, authN/authZ tested,
input validation complete, secrets external, headers configured.
Deployment: native compiles (if used), container builds + scans, health
checks respond, config valid for target environment, startup/memory measured.

## Best practices / failure interpretation

Run the loop before every PR; automate in CI; fix issues immediately rather
than accumulating debt; update dependencies regularly in small steps; test
native periodically; monitor performance trends across releases; document
breaking changes; validate config per environment. When a phase fails,
report which phase, the exact command, and the first actionable error —
"build failed" without phase/command wastes the next person's hour. Flaky
tests are quarantined with owner + expiry, never silently retried into green.
