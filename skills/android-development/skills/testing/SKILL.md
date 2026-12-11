---
name: android-testing
description: Phase 6 of android-development — testing strategy and device automation: unit, integration, Hilt and screenshot tests, plus Gradle test runs and adb/emulator checks. Use before claiming any Android work done, when writing tests, or when a bug needs reproducing on a device.
---

# Testing (Android Development, Phase 6)

Prove it works — with a test that ran, not a claim.

## The pyramid

1. **Unit tests** — fast, isolated logic: ViewModels, Repositories, UseCases. `runTest` + `StandardTestDispatcher` for coroutines.
2. **Integration tests** — Room DAOs, Retrofit against MockWebServer, Hilt tests with `@HiltAndroidTest` + `HiltAndroidRule`.
3. **UI / screenshot tests** — Compose correctness; Roborazzi (runs on the JVM, no emulator needed): `recordRoborazziDebug` to record, `verifyRoborazziDebug` to verify.

## Dependencies

JUnit, `kotlinx-coroutines-test`, `androidx.test`, Compose `ui-test-junit4`, `hilt-android-testing`, Roborazzi — all versioned in `libs.versions.toml`.

## Running tests (muse.exec)

- `./gradlew test` — unit tests. `./gradlew connectedCheck` — device tests (needs a device/emulator). `./gradlew recordRoborazziDebug` / `verifyRoborazziDebug` — screenshots.
- Read the output. A test passes only when the command ran and the output says so.

## Device / emulator automation (PARTIAL — honesty rule)

- **First, check the environment:** `adb --version`, `adb devices`, `ANDROID_HOME`, `emulator -list-avds`. If no SDK/device is present here, this part is partial: write the tests and hand the user the exact commands — never claim a device run happened.
- **If a device is present:** `adb install` / `adb shell am start` / `force-stop`, `adb logcat` filtered by package/tag/priority with deduplication, UI hierarchy dump (`uiautomator`) for semantic navigation — find elements by text, resource-id or content-description and tap/enter text (never pixel coordinates), gestures (swipe/scroll), key events, AVD boot/shutdown.
- One connected device is targeted automatically; with several, require the serial (`-s <serial>`).

## Bug-fix loop

Reproduce first — a failing test that shows the bug — then fix, then re-run. A fix without a reproducing test is unverified.

## Return contract

Return: tests written/run with their commands and outputs (pass/fail counts), device checks done or explicitly marked partial with the handover commands, and any failures with file:line.
