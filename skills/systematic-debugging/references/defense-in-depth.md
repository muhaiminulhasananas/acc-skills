# Defense-in-Depth Validation

When a bug is caused by invalid data, adding validation at one place feels
sufficient. That single check can be bypassed by a different code path, a
refactor, or a mock.

**Core principle:** validate at every layer the data passes through. Make the
bug structurally impossible.

## Why multiple layers

One validation: "We fixed the bug."
Four layers: "We made the bug impossible."

Different layers catch different cases: entry validation catches most bugs,
business logic catches edge cases, environment guards prevent
context-specific dangers, debug logging helps when the other layers fail.

## The four layers

### Layer 1: Entry-point validation

Reject obviously invalid input at the API boundary.

```kotlin
fun savePartnerEmail(email: String) {
    require(email.isNotBlank()) { "Partner email cannot be empty" }
    require(email.contains("@")) { "Partner email is not an address: $email" }
    // ... proceed
}
```

### Layer 2: Business-logic validation

Ensure the data makes sense for this operation.

```kotlin
fun startBlocking(partnerEmail: String) {
    require(partnerEmail.isNotBlank()) {
        "Partner email required before blocking can start"
    }
    // ... proceed
}
```

### Layer 3: Environment guards

Refuse a dangerous operation in the wrong context.

```kotlin
// In tests, refuse a file write outside the temp directory
fun writeTestFile(path: String) {
    if (isTestEnvironment) {
        require(path.startsWith(tempDir)) {
            "Refusing test file write outside temp dir: $path"
        }
    }
    // ... proceed
}
```

### Layer 4: Debug instrumentation

Capture context for forensics before the operation runs.

```kotlin
fun startBlockingService() {
    Log.d("DEBUG", "About to start blocking: flag=$blockerEnabled " +
        "email set=${partnerEmail.isNotBlank()} " +
        "stack=${Exception().stackTraceToString()}")
    // ... proceed
}
```

## Applying the pattern

When a bug is found:

1. **Trace the data flow** — where does the bad value originate, and where is
   it used?
2. **Map all checkpoints** — list every point the data passes through.
3. **Add validation at each layer** — entry, business logic, environment,
   debug logging.
4. **Test each layer** — try to bypass layer 1 and confirm layer 2 catches
   it. A layer with no test is a hope, not a guard.

## Worked example — empty partner email

**Bug:** an empty partner email reached the blocking service, and the service
started with no partner to approve unlocks.

**Data flow:** settings screen → empty string → repository → service start.

**Four layers added:**

- Layer 1: the settings screen rejects a blank email at save time.
- Layer 2: the repository refuses to store a blank partner email.
- Layer 3: in tests, the service refuses to start outside the test temp
  directory.
- Layer 4: a log line records the email state before every service start.

**Result:** the bug cannot be reproduced through any code path, and the next
failure leaves a log trail instead of silence.

## Key insight

All four layers were necessary. During testing, each layer caught bugs the
others missed: different code paths bypassed entry validation, mocks bypassed
business-logic checks, edge cases on different devices needed environment
guards, and debug logging identified structural misuse.

**Do not stop at one validation point.** Add checks at every layer.
