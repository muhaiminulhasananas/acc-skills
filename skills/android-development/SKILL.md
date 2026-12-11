---
name: android-development
description: "Build, fix, review and test Kotlin Android apps — Clean Architecture with Hilt, ViewModel + StateFlow, Repository with Room/Retrofit offline-first, coroutines, Jetpack Compose UI + Navigation 3, Gradle convention plugins, testing, performance and accessibility. Use when writing or refactoring Android code, fixing an Android bug, setting up or speeding up a Gradle build, testing an app, or migrating XML/RxJava to Compose/coroutines. Do NOT use for web apps, iOS, or non-Android Kotlin."
---

# Android Development (Muse)

Modern Kotlin Android development — 17 focused source skills (new-silvermoon/awesome-android-agent-skills, 1,004★) distilled into 7 grouped agents. One orchestrator, one agent per area. The Muse version adds what the originals lack: an orchestrated loop (understand → design → build → verify), Muse-native tooling (`muse.exec` for Gradle/adb, GitHub connector for code review), and an honest environment check — device work is only claimed when it actually ran.

Works for any Kotlin Android app — View-based or Compose, single- or multi-module. Not tied to any single app.

## Dispatch — one agent per area

| When | Sub-skill (agent) | Does |
|---|---|---|
| New feature, refactor, structure question | `skills/architecture/SKILL.md` | Layers, Hilt, modularization, ViewModel state, data layer |
| Background work, API calls, threading bugs | `skills/concurrency-networking/SKILL.md` | Coroutines rules, concurrency review, Retrofit |
| Writing or fixing UI | `skills/compose-ui/SKILL.md` | State hoisting, Coil, Navigation 3, accessibility |
| Slow UI or slow builds | `skills/performance/SKILL.md` | Compose runtime audit, Gradle build perf |
| Build setup, Gradle files | `skills/build-gradle/SKILL.md` | Convention plugins, version catalogs |
| Before claiming done | `skills/testing/SKILL.md` | Unit/integration/screenshot tests, device checks |
| Modernizing old code | `skills/migration/SKILL.md` | XML→Compose, RxJava→coroutines |

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task context (subagents don't inherit context). Architecture first for new work; testing last before any completion claim; performance and migration on demand. A subagent's "success" report is never evidence on its own — verify on disk before the next step.

## The loop

1. **Understand** — read the code (`muse.read`), find the real cause before touching anything.
2. **Design** — smallest change that fits the existing architecture (karpathy: surgical changes, simplicity first).
3. **Build** — write the code through the right area agent.
4. **Verify** — build + test via Gradle; never claim done without fresh evidence.

## Honesty rules (never bend)

- **Device work is partial.** Muse's VM has no Android SDK by default. Before any `adb`, emulator or `./gradlew` command, check the environment (`adb --version`, `ANDROID_HOME`, `./gradlew --version`). If the SDK is absent, do the code-side work and give the user the exact commands to run on their machine — never claim a device run happened.
- **A fix is done only when the build or test ran and its output was read.** `./gradlew build`, `./gradlew test`, or the relevant task — with the output in hand.
- **Never invent** a device, API level, dependency version or test result. If you cannot run it, say so and hand over the command.
- **Language:** deliver in the language the user is writing in. For AI Studio copy-paste, give the text inline in chat, not only as a file.
- **Secrets:** never ask for, accept, or paste a password, token or PIN in chat.

## When NOT to use

- Web apps (use app-creation), iOS, or backend work.
- A one-line factual Android question — just answer it.
