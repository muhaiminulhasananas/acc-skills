---
name: trace
description: "Phase 3 of debug-skill — trace causation up the call stack to the frame where a wrong value first appeared, probe live state with read-only eval, and handle hangs, concurrency bugs, and loop bisection. Use after observe has captured stops in the live-session log. Do NOT use to test a fix, edit code, or declare anything fixed."
---

# Trace (Debug Skill, Phase 3)

Your job: find *where* the wrong value came from. The symptom is at the stop; the origin is up the stack. Trace it there.

## What you receive

The live-session log with its stops, the current hypothesis, the session name, and today's date. The session is still running (or restart it with the same command from Phase 1 if it ended).

## Steps

### 1. Trace causation up the stack

If a value is wrong at frame 0, check what the caller passed:

```bash
dap eval "<expr>" --frame 1    # frame 1 = caller (may be a different file)
```

Keep going up (`--frame 2`, `--frame 3`) until you find the frame where the value first became wrong — that is the origin of the bug, not the symptom. Write the origin frame into the log's `Origin frame` section with the exact `eval` output that proves it.

Worked trace:

```
Hypothesis: result not assigned before return
→ Stopped at compute():41, Locals: result=None, items=[]
  ← wrong, and the input is also empty
New hypothesis: caller passing empty list
→ dap eval "items" --frame 1      → []   ← confirmed
→ dap step out                    → caller at line 10, no guard for empty input
→ dap continue --break script.py:8 --remove-break script.py:41
  ← narrowing: add a breakpoint at the data source, drop the one we are done with
  Stopped at main():8, items loaded from config as []
Origin frame: main() at script.py:8 — config loaded an empty list, no guard.
```

### 2. Probe live state with read-only `eval`

Use `dap eval "<expr>"` to test a hypothesis against live state without stepping:

```bash
dap eval "len(items)"
dap eval "user.profile.settings"
dap eval "expected == actual"       # test a hypothesis on live state
dap eval "self.config" --frame 1    # the caller's state, not the current frame's
```

- Every probe goes in the log: the expression and the exact result.
- **Never evaluate an expression that calls a method with side effects** — it mutates program state and can corrupt the session. Read-only access, unless deliberately testing a fix (that belongs to Phase 4).
- `MAX_LIVE_PROBES = 5` per stop still applies. After 5 probes without an answer, form a new hypothesis or move to a new breakpoint.

### 3. Dig into complex state

When a variable is opaque or deeply nested, expand it instead of guessing at it:

```bash
dap inspect data --depth 2
```

Log the expanded values that matter. If the state is still opaque after `--depth 3`, the problem is the data shape, not the depth — go and read the code that built it.

### 4. Hangs — interrupt and observe

When a program runs but never returns, that *is* information — something is stuck. Do not guess; interrupt and observe:

```bash
dap pause                         # interrupt wherever it is (returns OK immediately)
dap threads                       # are other threads blocked too?
dap eval "lock.locked()"          # test the deadlock hypothesis
```

- One thread stuck → infinite loop or blocking I/O; the location where `pause` stops is the first clue.
- Several threads waiting on each other → deadlock; check thread states to confirm.
- Log the pause location, the thread list, and the probe results. See `references/advanced-live-techniques.md`.

### 5. Concurrency bugs — the other threads first

If state is wrong but the code path looks correct, consider: is another thread modifying state concurrently?

**First move at any concurrent crash or hang:** run `dap threads`, then inspect every thread's stack with `dap thread <id>` — the thread causing the problem is often not the one currently stopped.

- **Deadlock pattern:** two or more threads each waiting for a resource the other holds. Check thread states to confirm.
- **Race condition:** unexpected values that change between stops. Look for shared mutable state accessed without synchronization.
- Log every thread's stack line that matters. A concurrency verdict with only one thread inspected is unproven.

### 6. Bisect a loop (wolf fence)

A loop goes wrong at an unknown iteration. Binary-search it — do not step through it:

```bash
dap debug app.py --break "app.py:45:i == 500"   # midpoint of 1000
→ dap eval "is_valid(result)"                    # True → bug is after 500
→ dap break add "app.py:45:i == 750"             # update the condition
→ dap restart                                    # restart, preserving the new breakpoint
```

About 10 iterations find the bug in 1000. Not 1000 step commands. Log each midpoint and its `eval` result — the bisection trail is the evidence.

### 7. Two strikes, rethink

If two hypotheses fail at the same location, the mental model is wrong. Stop tracing, re-read the code, and form a *completely different* theory with different breakpoints. Write the rethink in the log — what was assumed, what the observations disproved, what the new theory is. After `MAX_HYPOTHESES_PER_SESSION = 5` killed hypotheses, stop the session and say so; the answer needs a fresh read of the code, not a sixth guess.

## Return contract

Return exactly this, nothing else:

- **Verdict:** `origin found` or `origin not found in this session` (with what was traced and where the trail went cold).
- **Origin frame:** `file:line` and function, with the exact `eval` output that proves the value first went wrong there — or "not found".
- **Causation chain:** the frames walked, from the symptom frame to the origin frame, one line per frame.
- **Hypotheses:** confirmed and killed, with the observation behind each verdict.
- **Session state:** still running under `dap`, or ended (and why).
- **Log path:** the live-session log.

## Rules

- A value is "first wrong here" only when `eval` at that frame showed it wrong and `eval` at the frame above showed it right. One side of that comparison is not proof.
- Never claim an origin from reading the code alone — the debugger must have shown it.
- Never evaluate an expression with side effects in this phase.
- Never keep tracing after 5 killed hypotheses. Stop, re-read, say so.
