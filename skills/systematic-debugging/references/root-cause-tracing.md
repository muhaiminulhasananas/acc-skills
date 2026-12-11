# Root Cause Tracing

Bugs often show up deep in the call stack — a crash in the blocker service, a
file created in the wrong directory, a database opened with the wrong path.
The instinct is to fix where the error appears. That treats a symptom.

**Core principle:** trace backward through the call chain until the original
trigger is found, then fix at the source.

## When to use

- The error happens deep in execution, not at the entry point.
- The stack trace shows a long call chain.
- It is unclear where the invalid data originated.
- A value is wrong and nobody knows which code set it.

If the trace reaches a dead end — a library, a service the user does not own —
fix at the symptom point and say so plainly in the evidence file. A dead end
is a result, not a reason to keep guessing.

## The tracing process

### 1. Observe the symptom

Write the exact error and the exact wrong value into the evidence file.
Example: `blocker toggle writes ON, but the service never starts`.

### 2. Find the immediate cause

What code directly produces the wrong value?

```kotlin
// The service reads a flag — and the flag is false
if (blockerEnabled) startBlockingService()
```

### 3. Ask: what called this?

One level up, with the value it passed.

```kotlin
BlockerViewModel.toggle()        // writes blockerEnabled = true
  → called by BlockerScreen      // passes the tap event
  → called by the toggle onClick // the user tapped
```

### 4. Keep tracing up

At each level, check the value passed in. The first level that received a
good value and produced a bad one is the break. Keep going while each level
received a bad value from above.

```kotlin
// The ViewModel wrote to its own state — but the service reads a
// different flag from the repository, and nothing ever writes that one.
```

### 5. Find the original trigger

Where did the bad value first appear? That is the root cause, and the fix
goes there — not at the layer that reported it.

## Adding stack traces

When the trace cannot be followed by reading alone, add instrumentation
before the failing operation:

```kotlin
// Before the operation that misbehaves
Log.e("DEBUG", "About to start blocking service: enabled=$blockerEnabled " +
    "repoFlag=${repository.blockerEnabled} " +
    "stack=${Exception().stackTraceToString()}")
```

- Log **before** the operation, not after it fails.
- Include context: the inputs, the current state, the working directory or
  environment, a timestamp.
- In tests, log to the test output directly — a logger may be suppressed.
  On Android, read it back with `adb logcat | grep DEBUG`.

Read the trace for the file and line that triggered the call, and for the
pattern: the same test, the same parameter, the same state.

## Finding which test pollutes state

If something unwanted appears during tests but no one knows which test
causes it, run the bisection script in this folder:

```bash
bash ./find-polluter.sh 'app/build/polluted-file' 'src/test/**/*.kt'
```

It runs the tests one by one and stops at the first one that creates the
marker. For a web project the same script works with `npm test` and a
`src/**/*.test.ts` pattern.

## Worked trace — ExampleApp blocker toggle

**Symptom:** the toggle shows ON, the service never starts.

1. Service reads `repository.blockerEnabled` → `false`.
2. `BlockerViewModel` writes `blockerEnabled = true` → to its own state only.
3. Nothing ever writes `repository.blockerEnabled`.
4. The ViewModel was written to hold the state, and the service was written
   to read the repository — two sources of truth, never connected.

**Root cause:** the toggle writes a ViewModel flag the service never reads.
**Fix at the source:** the toggle writes the repository flag, and the
ViewModel observes the repository. **Also add defense-in-depth:** the service
refuses to start with an uninitialised flag, and a log line records the flag
value before every start.

## Key principle

```
Found immediate cause → Can trace one level up?
  yes → trace backward → is this the source?
    no  → trace backward again
    yes → fix at source → add validation at each layer → bug impossible
  no  → never fix the symptom alone; report the dead end
```

**Never fix where the error appears.** Trace back to the original trigger.
