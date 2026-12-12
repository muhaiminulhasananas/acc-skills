# Phase Commands (springboot-verification reference)

Adapt to the project's configured plugins; do not invent a new rule set
mid-verification. Always use the wrapper (`./mvnw`, `./gradlew`).

## Build
```bash
./mvnw -T 4 clean verify -DskipTests
./gradlew clean assemble -x test
java -version   # record JDK; note Boot version changes in the report
```

## Static analysis
```bash
./mvnw spotbugs:check pmd:check checkstyle:check
./gradlew checkstyleMain pmdMain spotbugsMain
./mvnw spotless:check        # or spotless:apply then re-check diff
./gradlew spotlessCheck
```
Report new-vs-pre-existing: run on the base commit or use diff-scoped
reporting where available; gate on no new violations.

## Tests and coverage
```bash
./mvnw test                  # unit + slices
./mvnw verify                # + integration (Testcontainers) + JaCoCo
./mvnw jacoco:report
./gradlew test jacocoTestReport
```
Capture: run/passed/failed/skipped counts, slowest tests, line+branch
coverage vs threshold, whether integration tests used real containers.
Example test shapes the loop expects to exist: Mockito unit tests for
services (valid + duplicate/conflict paths), Testcontainers repository
tests against the real engine, MockMvc tests for 201/400/401/403 paths.

## Security scans
```bash
./mvnw org.owasp:dependency-check-maven:check
./gradlew dependencyCheckAnalyze
# Secret scanning over tree and history (tool of choice)
gitleaks detect --source . ; trufflehog git file://.   # examples
# Smell greps over changed code
grep -rn "System\.out\.print" src/main --include='*.java'
grep -rn "allowedOrigins.*\*" src/main --include='*.java'
grep -rn "permitAll" src/main --include='*.java'
grep -rnE "password\s*=\s*\"" src/main --include='*.java' --include='*.yml'
```
Every grep hit gets a human verdict; greps are leads, not findings.
CVE triage: severity, reachability, fixed version, exception expiry.

## Diff review
```bash
git diff --stat
git diff
git log --oneline -5
```
Checklist: debug logs removed; error/status semantics deliberate;
transactions and validation present; config changes documented with env
implications; migrations forward-safe and tested; no unrelated files;
description matches the change.

## Smoke test
```bash
java -jar target/app.jar --spring.profiles.active=staging &
curl -fs localhost:8080/actuator/health
# one representative write + read, then graceful shutdown check
```
Production-like config, real migrations, health/readiness distinction,
startup time noted.

## Continuous mode
During long sessions: shortened loop (compile + affected tests + static on
changed files) every significant change or 30–60 minutes; full loop before
PR/deploy and after dependency upgrades. Treat warnings as defects in
production systems: keep the baseline clean or explicitly recorded, so new
warnings are visible.

## Report template (full)
```text
VERIFICATION — <service> @ <commit> (<date>, JDK/Boot versions)
Build: PASS/FAIL (command)
Static: PASS/FAIL (new: N, pre-existing: M)
Tests: PASS/FAIL (run/passed/failed/skipped; slowest: ...)
Coverage: lines X% branches Y% (threshold A/B)
Security: PASS/FAIL (CVEs by severity; secret scan; smell verdicts)
Diff: N files reviewed; migrations/config notes
Smoke: PASS/FAIL/not run (reason)
Verdict: READY / NOT READY — caveats named in this line
Issues to fix: numbered, each with command/evidence
```

## Worked test examples the loop relies on

Unit (service, mocked repository):
```java
@ExtendWith(MockitoExtension.class)
class UserServiceTest {
  @Mock UserRepository repo;
  @InjectMocks UserService service;

  @Test void createsUser() {
    var dto = new CreateUser("Alice", "alice@example.com");
    when(repo.save(any())).thenAnswer(inv -> inv.getArgument(0));
    assertThat(service.create(dto).name()).isEqualTo("Alice");
  }

  @Test void duplicateEmailThrows() {
    var dto = new CreateUser("Alice", "taken@example.com");
    when(repo.existsByEmail(dto.email())).thenReturn(true);
    assertThatThrownBy(() -> service.create(dto))
        .isInstanceOf(DuplicateEmailException.class);
  }
}
```

Integration (real database via Testcontainers):
```java
@SpringBootTest
@Testcontainers
class UserRepositoryIT {
  @Container static PostgreSQLContainer<?> db =
      new PostgreSQLContainer<>("postgres:16-alpine").withDatabaseName("testdb");

  @DynamicPropertySource
  static void props(DynamicPropertyRegistry r) {
    r.add("spring.datasource.url", db::getJdbcUrl);
    r.add("spring.datasource.username", db::getUsername);
    r.add("spring.datasource.password", db::getPassword);
  }
  @Autowired UserRepository repo;
  @Test void findsByEmail() {
    repo.save(new User("Alice", "alice@example.com"));
    assertThat(repo.findByEmail("alice@example.com")).isPresent();
  }
}
```

API (MockMvc slice): valid create returns 201 with body fields asserted via
jsonPath; invalid email returns 400; anonymous admin access returns 401/403.
A verification run whose suite lacks these negative paths is weaker than its
coverage number suggests — note it in the report.

## Format gate
Spotless (or project formatter) check in the loop; apply-then-diff so
formatting changes are visible, never silently mixed into feature diffs.
