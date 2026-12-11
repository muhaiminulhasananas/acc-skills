---
name: observe
description: "Phase 2 of debug-skill — start the dap session, stop at breakpoints, read the full context at each stop (location, source, locals, call stack, output), step by the 3-step rule, and manage breakpoints mid-session. Use after setup has confirmed dap and the backend and written the start command. Do NOT use to trace causation up the stack (that is the trace phase), to test a fix, or to declare anything fixed."
---

# Observe (Debug Skill, Phase 2)

Your job: run the program under the debugger and record what it *actually does* at each stop. You observe; you do not explain why yet.

## What you receive

The start command from Phase 1, the session name, the hypothesis, the live-session log path, and today's date.

## Steps

### 1. Start the session with the exact command from Phase 1

Run it with `muse.exec`. Example:

```bash
dap debug app.py --session shop-example-checkout-live --break app.py:42
```

Every `dap` execution command returns full context automatically: current location, surrounding source, local variables, call stack, and program output. No follow-up call is needed to see the state — read what came back.

### 2. At each stop, ask three questions and write the answers in the log

- Do the local variables have the values I expected?
- Is the call stack showing the code path I expected?
- Does the output so far reveal anything unexpected?

Log one entry per stop: `file:line`, the locals verbatim, the stack verbatim, and expected-vs-seen in one line each. Copy, never paraphrase from memory.

Example stop, as it should appear in the log:

```
Stopped at compute() · script.py:41
  39:   def compute(items):
  40:       result = None
> 41:       return result
Locals: items=[]  result=None
Stack:  main [script.py:10] → compute [script.py:41]
Output: (none)
```

If the program exits before hitting a breakpoint:

```
Program terminated · Exit code: 1
```

→ Move breakpoints earlier, or restart with `--stop-on-entry` (small programs only). Log the exit and what was changed.

### 3. Advance by the stepping rules

Choose how to advance based on what is suspected — and obey the budgets:

| Command | When |
|---|---|
| `dap step` | Step over — trust this call, advance to the next line |
| `dap step in` | Step into — the inside of this function is suspect |
| `dap step out` | Step out — in the wrong place, return to the caller |
| `dap continue` | Jump to the next breakpoint |
| `dap continue --to file:line` | Run to a line once (temporary breakpoint, auto-removed) — to see what `x` holds at line 50 |
| `dap context` | Re-inspect current state without stepping |
| `dap output` | Drain buffered stdout/stderr without full context |
| `dap inspect <var> --depth N` | Expand a nested or complex variable |
| `dap pause` | Interrupt a running or hanging program |
| `dap restart` | Restart with the same args and breakpoints (at most `MAX_RESTARTS = 3` per session without a new observation) |

**`MAX_CONSECUTIVE_STEPS = 3`.** If you have stepped 3 times in a row, stop stepping: set a breakpoint at the next point of interest instead. Stepping is for confirming a single line, not for walking a program. Each stop shows the current `file:line` so you always know where you are.

**`MAX_LIVE_PROBES = 5` per stop.** `dap eval` and `dap inspect` are probes — after 5 at one stop, form a new hypothesis or move to a new breakpoint. Probing without a question is guessing.

### 4. Manage breakpoints mid-session — progressive narrowing, no restart

As you learn more, add breakpoints deeper in the suspect code and remove ones that have served their purpose:

```bash
dap continue --break app.py:50              # add a breakpoint deeper, then continue
dap continue --remove-break app.py:20       # drop a breakpoint you are done with
dap break add app.py:42 app.py:60           # add several at once
dap break list                              # see what is set
dap break clear                             # start fresh
```

If a breakpoint is on an invalid line or the adapter adjusts it, `dap` warns you in the output — log the warning verbatim and adjust. At most `MAX_BREAKPOINTS = 8` set at once; more than that means there is no hypothesis — go back to bisecting with two.

### 5. Set breakpoints strategically

- Set where the problem *begins*, not where it *manifests*. An exception at line 80 has its root cause upstream — start earlier.
- Uncertain? Bisect: `--break f:20 --break f:60` — wrong state before or after halves the search space.
- **Boundaries** — where data crosses a format, representation, or module boundary; state is cleanest here.
- **State transitions** — the line that assigns or mutates the corrupted value.
- **Wrong branch** — the condition whose inputs led to the bad path.
- **Antipatterns** — never break inside library code; break at the call site instead. Never use unconditional breakpoints in tight loops — use conditions:
  - `dap debug app.py --break "app.py:42:i == 100"` — skip 99 iterations, stop on the one that matters.
  - `dap debug app.py --break "app.py:30:user_id == 123"` — reproduce a user-specific bug.
- **Invariant breakpoints** — conditional breakpoints as runtime assertions, stopping the *moment* something goes wrong:
  - `dap debug app.py --break "bank.py:68:balance < 0"` — catch the overdraft.
  - `dap debug app.py --break "pipe.py:30:type(val) != int"` — type violation.

### 6. Hand over the observations, with no cause claimed yet

- The log now holds every stop and every probe. Phase 3 traces causation from them.
- If a hypothesis was killed by an observation, write it in `Killed hypotheses` with the observation that killed it — killed hypotheses are progress, not wasted time.

## Return contract

Return exactly this, nothing else:

- **Verdict:** `observed` (at least one stop captured) or `not observed` (program exited before any breakpoint, or the session failed — with what was tried).
- **Stops:** the list of `file:line` stops, each with its verbatim locals and stack, copied from the log.
- **Surprises:** the values or paths that did not match expectation, one line each.
- **Hypotheses killed:** any hypothesis an observation disproved, with the killing observation.
- **Session state:** still running under `dap`, or ended (and why).
- **Log path:** the live-session log.

## Rules

- Never claim a cause in this phase. Observation first, causation in Phase 3.
- Never paraphrase a stop's locals or stack. Copy them verbatim or say they were not captured.
- Never step more than 3 times in a row. Never probe more than 5 times at one stop.
- Never restart more than 3 times without a new observation.
- Never evaluate an expression with side effects in this phase — read-only probes only.
