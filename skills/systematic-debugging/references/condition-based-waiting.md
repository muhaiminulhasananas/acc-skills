# Condition-Based Waiting

Flaky tests often guess at timing with arbitrary delays. That creates race
conditions: the test passes on a fast machine and fails under load or in CI.

**Core principle:** wait for the actual condition, not a guess about how long
it takes.

## When to use

- Tests use arbitrary delays (`Thread.sleep`, `setTimeout`, `time.sleep()`).
- Tests are flaky — they pass sometimes and fail under load.
- Tests time out when run in parallel.
- Waiting for an async operation to finish.

**Do not use when testing actual timing behaviour** — debounce, throttle
intervals, animation durations. There, a fixed delay is the behaviour under
test. Always document why the delay is needed.

## Core pattern

```kotlin
// BEFORE: guessing at timing
Thread.sleep(300)
val result = getResult()
check(result != null)

// AFTER: waiting for the condition
val result = waitFor(timeoutMs = 5000) { getResult() }
check(result != null)
```

```kotlin
// Generic polling helper — poll every 10 ms, never loop forever
suspend fun <T> waitFor(
    description: String,
    timeoutMs: Long = 5000,
    condition: () -> T?
): T {
    val start = System.currentTimeMillis()
    while (true) {
        val result = condition()          // call the getter inside the loop
        if (result != null) return result // — never cache state before it
        if (System.currentTimeMillis() - start > timeoutMs) {
            throw IllegalStateException(
                "Timeout waiting for $description after ${timeoutMs}ms"
            )
        }
        delay(10)
    }
}
```

The same shape in TypeScript:

```typescript
async function waitFor<T>(
  condition: () => T | undefined | null | false,
  description: string,
  timeoutMs = 5000
): Promise<T> {
  const startTime = Date.now();
  while (true) {
    const result = condition();
    if (result) return result;
    if (Date.now() - startTime > timeoutMs) {
      throw new Error(`Timeout waiting for ${description} after ${timeoutMs}ms`);
    }
    await new Promise(r => setTimeout(r, 10)); // Poll every 10ms
  }
}
```

## Quick patterns

| Scenario | Pattern |
|---|---|
| Wait for an event | `waitFor("DONE event") { events.find { it.type == "DONE" } }` |
| Wait for a state | `waitFor("ready state") { if (machine.state == "ready") machine else null }` |
| Wait for a count | `waitFor("5 items") { if (items.size >= 5) items else null }` |
| Wait for a file | `waitFor("output file") { if (File(path).exists()) File(path) else null }` |
| Complex condition | `waitFor("ready and value > 10") { if (obj.ready && obj.value > 10) obj else null }` |

## Common mistakes

- **Polling too fast** — checking every 1 ms wastes CPU. Poll every 10 ms.
- **No timeout** — the loop runs forever when the condition never arrives.
  Always include a timeout with a clear error naming the condition.
- **Stale data** — caching state before the loop and re-checking the cache.
  Call the getter inside the loop for fresh data every poll.

## When an arbitrary timeout IS correct

```typescript
// First: wait for the triggering condition
await waitForEvent(manager, 'TOOL_STARTED');
// Then: wait for timed behaviour — 200 ms = 2 ticks at 100 ms intervals
await new Promise(r => setTimeout(r, 200));
```

Requirements: first wait for the triggering condition, base the delay on
known timing rather than a guess, and write a comment explaining why.

## Real-world impact

From the original debugging session: 15 flaky tests fixed across 3 files,
pass rate from 60% to 100%, execution 40% faster, no more race conditions.
