# Kover, commands, and CI

## Kover Gradle configuration
```kotlin
// build.gradle.kts
plugins {
    kotlin("jvm")
    id("org.jetbrains.kotlinx.kover")
}

kover {
    reports {
        filters {
            excludes {
                classes("*.generated.*", "*Config")
                annotatedBy("javax.annotation.Generated")
            }
        }
        verify {
            rule {
                minBound(80)               // overall line coverage %
            }
            rule("domain logic") {
                includes { packages("com.example.domain") }
                minBound(95)
            }
        }
    }
}

tasks.test { useJUnitPlatform() }
```
Targets: critical logic 100%, public APIs 90%+, general 80%+,
generated/config excluded. A single global number invites gaming;
per-package rules on domain code keep the gate honest.

## Commands
```bash
./gradlew test                                   # all tests
./gradlew test --tests "com.example.UserServiceTest"
./gradlew test --tests "*rejects duplicate*"     # by name pattern
./gradlew test --info                            # verbose
./gradlew koverHtmlReport                        # HTML report
./gradlew koverVerify                            # threshold gate
./gradlew koverXmlReport                         # CI consumption
# open build/reports/kover/html/index.html   (macOS)
# xdg-open ...                               (Linux)
# start ...                                  (Windows)
./gradlew detekt ktlintCheck                     # static analysis/format
./gradlew -t test                                # continuous
```

## CI (GitHub Actions shape)
```yaml
name: test
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: {distribution: temurin, java-version: 21}
      - uses: gradle/actions/setup-gradle@v4
      - run: ./gradlew test koverVerify detekt
      - if: always()
        uses: actions/upload-artifact@v4
        with:
          name: test-reports
          path: build/reports/
```
Cache Gradle dependencies; upload test/coverage reports on failure;
fail the build on `koverVerify`, not just on test failures.

## Decision table: test technique by code shape
| Code shape | Technique |
|---|---|
| Pure function, many inputs | Property-based + a few examples |
| Input/output matrix | `withData` data-driven |
| Suspend service with collaborators | MockK `coEvery` + `runTest` |
| Flow/stream | `take(n).toList()`, cancellation test |
| Time/delay logic | `StandardTestDispatcher`, virtual time |
| HTTP routes | Ktor `testApplication` |
| DB queries | Integration test, real DB (Testcontainers) |
| Legacy untestable code | Characterization tests first, then refactor |

## Flakiness and speed
Shared state, real time, real network, and dispatcher surprises cause
almost all flakes. Inject clocks/dispatchers, fake network at the client
boundary, isolate DB state per test, and run tests in random order
occasionally to expose coupling. Keep unit tests dominant; integration
tests segregated (`integrationTest` source set/task) so the inner loop
stays under a minute.
