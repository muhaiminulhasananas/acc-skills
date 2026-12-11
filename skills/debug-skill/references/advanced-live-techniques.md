# Advanced Live Techniques

Read this only when the trace phase needs it — a hang, a concurrency bug, a deeply nested value, or a loop that goes wrong at an unknown iteration. The main skill and the trace phase state the rules; this file holds the moves.

## When the program hangs

When a program runs but never returns, that *is* information — something is stuck. Do not guess; interrupt and observe.

```
Bug: program hangs (infinite loop or deadlock)

→ dap pause                         ← interrupt wherever it is (returns OK immediately)
  [the already-blocking debug/continue/step call returns auto-context: location + locals]
  Stopped at process() · worker.py:55, locals: i=99999
→ dap threads                       ← are other threads blocked too?
→ dap eval "lock.locked()"          ← test the deadlock hypothesis
Root cause: lock never released. Fix → dap stop.
```

Check: is it one thread stuck (infinite loop, blocking I/O), or are multiple threads waiting on each other (deadlock)? The location where `pause` stops is the first clue.

## Digging into complex state

When a variable is opaque or deeply nested, expand it: `dap inspect data --depth 2`. Log the expanded values that matter. If the state is still opaque after `--depth 3`, the problem is the data shape, not the depth — go and read the code that built it.

## Concurrency bugs

If state is wrong but the code path looks correct, consider: is another thread modifying state concurrently?

**First move at any concurrent crash or hang:** run `dap threads`, then inspect every thread's stack with `dap thread <id>` — the thread causing the problem is often not the one currently stopped.

- **Deadlock pattern**: two or more threads each waiting for a resource the other holds. Check thread states to confirm.
- **Race condition**: unexpected values that change between stops. Look for shared mutable state accessed without synchronization.

A concurrency verdict with only one thread inspected is unproven — log every thread's stack line that matters.

## Bisecting loops (wolf fence)

A loop goes wrong at an unknown iteration. Binary-search it — do not step through it:

```
dap debug app.py --break "app.py:45:i == 500"   # midpoint of 1000
→ dap eval "is_valid(result)"                    # True → bug is after 500
→ dap break add "app.py:45:i == 750"             # update the condition
→ dap restart                                    # restart, preserving the new breakpoint
```

About 10 iterations find the bug in 1000. Not 1000 step commands. Log each midpoint and its `eval` result — the bisection trail is the evidence.
