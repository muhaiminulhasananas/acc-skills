---
name: android-build-gradle
description: Phase 5 of android-development — scalable Gradle build logic with convention plugins and version catalogs. Use when setting up a new project, cleaning up duplicated build files, adding a module, or fixing a Gradle configuration problem.
---

# Build & Gradle (Android Development, Phase 5)

One place owns the build logic; module files stay thin.

## Structure

- `build-logic/` as a composite build, included in `settings.gradle.kts` via `pluginManagement { includeBuild("build-logic") }`.
- `gradle/libs.versions.toml` is the single source for library AND plugin versions.
- Convention plugins in `build-logic/convention/src/main/kotlin/` (e.g. `AndroidApplicationConventionPlugin`), registered in the `gradlePlugin` block, applied in modules with `alias(libs.plugins.<id>)`.

## Convention plugin essentials

- Apply `com.android.application` / `com.android.library` + `org.jetbrains.kotlin.android` inside the plugin, not in every module.
- Centralize: `targetSdk`, compile options, Compose setup, Kotlin options, Hilt/KSP wiring — anything repeated across modules.
- `dependencyResolutionManagement { repositoriesMode.set(FAIL_ON_PROJECT_REPOS) }` with `google()` + `mavenCentral()`.

## Verification (Muse tools)

- Run through `muse.exec`: `./gradlew tasks`, `./gradlew build`, `./gradlew :app:assembleDebug`.
- Read the output, don't assume it. A build passes only when the command ran and its output says so.
- If Gradle is not installed here, say so and hand the user the exact commands — never claim a build ran.

## Rules

- No copy-pasted build blocks between modules — if two modules share it, it belongs in a convention plugin.
- Versions live in the catalog, never hardcoded in module files.
- Keep the build-logic module itself minimal: it configures, it does not contain app code.

## Return contract

Return: convention plugins added/changed, catalog entries added, modules touched, and the verification command + its result.
