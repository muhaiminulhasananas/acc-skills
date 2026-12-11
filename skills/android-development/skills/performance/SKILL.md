---
name: android-performance
description: Phase 4 of android-development — diagnose and fix slow Compose UI and slow Gradle builds. Use when the UI janks, scrolling stutters, recompositions explode, or the build takes too long.
---

# Performance (Android Development, Phase 4)

Find the real bottleneck first — then fix that, not something else.

## Compose runtime audit

1. **Code-first review** — check for the common smells before any profiling:
   - Unstable lambda captures (lambdas created in composition that capture changing values).
   - Expensive work inside composition (parsing, sorting, formatting — move to `remember` / ViewModel).
   - Missing `key` in `LazyColumn`/`LazyRow` items.
   - Unstable data classes (mutable `var` fields, non-stable types) breaking skippability.
   - Reading state too early (reading a `State` high in the tree forces the whole subtree to recompose).
   - Object allocation inside composition.
2. **Profile** — if a device or Android Studio is available, confirm with the Layout Inspector / Macrobenchmark; if not, say so and hand the user the exact profiling steps instead of guessing.
3. **Remediate** — smallest fix per smell (`remember`, `derivedStateOf`, stable types, keys, hoisted reads).
4. **Verify** — re-run the same scenario; report what changed (frame time, recomposition count) where measurable, and say plainly where it is not measurable here.

## Gradle build performance

1. **Quick diagnostics first:** `./gradlew --scan` (build scan) and `./gradlew --profile` (report in `build/reports/profile/`), plus the build timing summary — identify which phase is slow before changing anything.
2. **The 12 optimization patterns** (apply only the ones the diagnosis points at): configuration cache, build cache, parallel execution, larger JVM heap, non-transitive R classes, kapt → KSP, no dynamic dependencies, and the remaining cache/incremental-processing patterns.
3. **Verify** — re-run the same task and compare wall time; report the before/after.

## Rules

- Never "optimize" without a diagnosis — a guess that rebuilds the world is not a fix.
- Never claim a measured improvement without the measurement.
- Profiling needs a device or Android Studio; if neither is available, the code-first audit plus handover steps is the deliverable.

## Return contract

Return: bottleneck found (with evidence: file:line or profile output), fixes applied, and before/after numbers where measurable — or an honest "not measurable here" plus the steps to measure.
