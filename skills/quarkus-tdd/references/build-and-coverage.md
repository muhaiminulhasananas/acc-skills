# Build, coverage, and run commands

## Maven coverage configuration (complete shape)
```xml
<dependency>
  <groupId>io.quarkus</groupId>
  <artifactId>quarkus-jacoco</artifactId>
  <scope>test</scope>
</dependency>
<!-- in <build><plugins>: -->
<plugin>
  <groupId>org.jacoco</groupId>
  <artifactId>jacoco-maven-plugin</artifactId>
  <executions>
    <execution>
      <id>report</id>
      <phase>verify</phase>
      <goals><goal>report</goal></goals>
    </execution>
    <execution>
      <id>check</id>
      <phase>verify</phase>
      <goals><goal>check</goal></goals>
      <configuration>
        <rules>
          <rule>
            <element>BUNDLE</element>
            <limits>
              <limit><counter>LINE</counter><value>COVEREDRATIO</value>
                     <minimum>0.80</minimum></limit>
              <limit><counter>BRANCH</counter><value>COVEREDRATIO</value>
                     <minimum>0.70</minimum></limit>
            </limits>
          </rule>
        </rules>
        <excludes>
          <exclude>**/generated/**</exclude>
          <exclude>**/*Config.class</exclude>
        </excludes>
      </configuration>
    </execution>
  </executions>
</plugin>
```
Report: `target/site/jacoco/index.html`. Quarkus' jacoco extension handles
the `@QuarkusTest` (separate classloader) data merge; plain jacoco agent
setup alone under-reports Quarkus integration coverage.

## Commands
```bash
mvn quarkus:test                 # continuous testing while developing
mvn test -Dtest=PricingServiceTest
mvn test -Dtest='*Test'          # unit + resource tests
mvn verify                       # + integration tests + JaCoCo check
mvn verify -Dnative -Dquarkus.native.container-build=true  # native ITs
./mvnw test -Dquarkus.test.profile=ci
```

## Test profile example
```java
public class RealDbProfile implements QuarkusTestProfile {
    @Override public Map<String, String> getConfigOverrides() {
        return Map.of(
            "quarkus.datasource.devservices.enabled", "true",
            "quarkus.hibernate-orm.database.generation", "none",
            "quarkus.flyway.migrate-at-start", "true");
    }
}
```
Profiles isolate: real DB vs mocked repos, security enabled vs bypassed,
feature flags, broker Dev Services on/off. Keep profile count small —
each profile is another application boot in the suite.

## Decision table: which test level?
| Risk | Level | Why |
|---|---|---|
| Pricing/validation rules, state machines | Unit | fast, exhaustive edges |
| JSON shape, status codes, validation, auth | `@QuarkusTest` + REST Assured | contract + wiring |
| Queries, constraints, migrations, locking | Integration (Dev Services) | real SQL semantics |
| Route predicates, transforms, DLQ | Camel `AdviceWith` test | endpoint-level proof |
| Duplicate/out-of-order events | Handler unit + broker IT for ack semantics | idempotency logic vs transport |
| Native-image reflection gaps | Native integration test in CI | only visible in native build |

## Flakiness triage
Time-dependent assertions → inject a `Clock`. Async race → await a signal
(latch/future) with timeout, never `Thread.sleep`. Port collisions → let
Quarkus pick test ports. Shared DB state → truncate/unique data per test.
Test-order dependence → run shuffled (`-Dsurefire.runOrder=random`) in CI
occasionally to expose it. A flaky test is a bug: quarantine with an owner
and a deadline, do not retry-until-green silently.
