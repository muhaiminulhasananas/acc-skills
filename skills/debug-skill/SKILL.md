---
name: debug-skill
description: "Use when a program crashes, produces wrong output, hangs, or you need to see exactly what happens inside it while it runs — set breakpoints, step through execution, inspect live variable values and the call stack, and evaluate expressions against the running process with a real debugger (DAP), instead of guessing from print statements. Do NOT use to find a root cause from a bug report with no live run (use systematic-debugging for that — this skill is its observation instrument, not its replacement), and do NOT use for a fix whose cause is already proven."
---

# Debug Skill (Muse)

Observe what a running program *actually does* — live values, live path, live state — instead of guessing from print statements and re-runs.

## The boundary — read this first, it never blurs

There are two debugging skills and they do different jobs:

| | **debug-skill (this skill)** | **systematic-debugging** |
|---|---|---|
| Question it answers | "What is actually happening inside the running program right now?" | "What is wrong, and why — what is the root cause?" |
| Method | Live observation: breakpoints, stepping, inspecting live variables, evaluating expressions against the running process | Root-cause method: reproduce → isolate → hypothesize → test → fix → verify, with a hypothesis log |
| Output | A live-session log: observed values, the frame where a value first went wrong, the confirmed live behaviour | A verdict: `fixed` or `not fixed yet`, proven by the five re-test gate checks |
| Says "fixed"? | **Never.** This skill observes; it does not declare a fix. | **Only** when all five re-test gate checks pass. |

**How they work together:** when a bug report arrives with no known cause, **systematic-debugging owns the run**. This skill is dispatched as its observation instrument — inside its Phase 1 (reproduce the bug under the debugger), Phase 2 (isolate by tracing live state up the stack), and Phase 3 (test a hypothesis by evaluating an expression against live state). When the cause is proven and a fix is ready, the run hands back to systematic-debugging's fix-verify phase. Never run both skills as two separate full runs on the same bug, and never let this skill's live observations skip systematic-debugging's hypothesis log or re-test gate.

**When this skill owns the run:** the user asks to step through code, to see what a variable holds at a line while the program runs, to catch the moment a value goes wrong, or to debug a hang — a live-observation request, not a bug report. Even then, the findings go into the live-session log, and any fix still goes through systematic-debugging's verify step before the word "fixed" is used.

## When to use

- A program crashes, raises an unexpected exception, or produces wrong output, and reading the source alone cannot show why.
- A program hangs or never returns — interrupt it and observe where it is stuck.
- You need to understand how execution reached a state: which path ran, what the caller passed, where a value first became wrong.
- Print-statement debugging has been tried and is not revealing enough, or would need many re-runs.
- A ShopExample web service misbehaves locally (Node.js/TypeScript dev server) and you need to watch it run.

## When NOT to use

- A bug report with no live run yet and no known cause — use systematic-debugging; it will dispatch this skill when live observation is needed.
- A one-line fix whose cause is already proven — fix it, run the test, say what you did.
- A feature request or a change with no broken behaviour — that is building, not debugging.
- The ExampleApp Android app (Kotlin) — `dap` has no Android/Kotlin backend. Debug it with Android Studio's debugger and `adb logcat`, not this skill. See `references/backend-matrix.md`.
- A live Vercel deployment — a deployed serverless function cannot be attached to a live debugger. Reproduce locally under `dap` first; use Vercel deployment and function logs for the live side. See `references/backend-matrix.md`.
- Guessing a fix without observing. If the urge is to "try changing this and see", run systematic-debugging Phase 1 instead.

## Fixed budgets — the deterministic spine

| Budget | Value | When it is spent |
|---|---|---|
| `MAX_CONSECUTIVE_STEPS` | 3 | `dap step` commands in a row at one stop. After 3, stop stepping: set a breakpoint at the next point of interest instead. Stepping is for confirming a single line, not for walking a program. |
| `MAX_LIVE_PROBES` | 5 | `dap eval` / `dap inspect` probes per stop. After 5, form a new hypothesis or move to a new breakpoint — probing without a question is guessing. |
| `MAX_BREAKPOINTS` | 8 | Breakpoints set at session start. More than 8 means there is no hypothesis yet — bisect with 2 breakpoints instead. |
| `MAX_RESTARTS` | 3 | `dap restart` cycles in one session without a new observation. After 3, stop and re-read the code — the breakpoints are wrong, not the program. |
| `MAX_HYPOTHESES_PER_SESSION` | 5 | Live hypotheses tested in one session (shared with systematic-debugging's hypothesis log when one exists). After 5 killed, stop, re-read the code, and say so. |

Every budget is a stop condition, not a suggestion. Hitting a budget is a result: record it in the live-session log and say what happens next.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Setup | `skills/setup/SKILL.md` | Check `dap` and the language backend are installed; install only with the user's explicit approval; pick the session name and the starting breakpoint strategy; refuse out-of-scope targets (Android, live Vercel) with the right alternative |
| 2. Observe | `skills/observe/SKILL.md` | Start the session, stop at breakpoints, read the full context at each stop (location, source, locals, stack, output), step by the 3-step rule, manage breakpoints mid-session |
| 3. Trace | `skills/trace/SKILL.md` | Trace causation up the call stack to the frame where a value first went wrong; probe live state with read-only `eval`; handle hangs, concurrency, and loop bisection |
| 4. Verify + Close | `skills/verify-close/SKILL.md` | Test a proposed fix expression against live state with `eval`, restart to confirm end-to-end, write the live-session log, hand the verdict to systematic-debugging, always run `dap stop` |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents do not inherit context, so the brief carries the program path, the language, the bug or question in the user's words, the run folder path, and today's date). Phases run in order: setup → observe → trace → verify-close. A phase's "success" report is never evidence on its own — read the live-session log it wrote before dispatching the next phase.

## The live-session log — the one artefact every run produces

Path: `~/workspace/debug/<slug>/live-session.md`, created in Phase 1, appended in every later phase. `<slug>` is a short kebab-case name for the run (for example `shop-example-checkout-live`, `compute-returns-none`).

Contents, in order:

1. **Target:** program path, language, backend, session name, how it was started (command verbatim).
2. **Hypothesis:** one line — "I believe the bug is in X because Y" — or "no hypothesis yet; bisecting". A session with no hypothesis and no bisection plan does not start.
3. **Stops:** one entry per stop — `file:line`, the observed locals (verbatim), the stack (verbatim), what was expected vs what was seen.
4. **Probes:** every `dap eval` / `dap inspect`, the expression, and the exact result.
5. **Killed hypotheses:** each hypothesis that live observation disproved, with the observation that killed it. Killed hypotheses stay in the log — they stop the next person re-testing them.
6. **Origin frame:** the frame where the wrong value first appeared, or "not found in this session".
7. **Cleanup:** `dap stop` run, session ended, or "session left running — why".

If a systematic-debugging run already has a hypothesis log at `~/workspace/debug/<slug>/hypothesis-log.md`, this log links to it and shares hypothesis numbers — one bug, one numbering, never two competing logs.

## The observation rules

- **Observe before concluding.** A value is wrong only when the debugger showed it wrong. "Probably" is not an observation.
- **Two strikes, rethink.** If two hypotheses fail at the same location, the mental model is wrong. Re-read the code, form a *completely different* theory with different breakpoints.
- **Escalate gradually.** Start with `dap eval` to test a quick hypothesis. Use conditional breakpoints to filter noise. Fall back to full breakpoints + stepping only when interactive control is needed.
- **Set breakpoints instead of prints.** When the urge is to print something, set a breakpoint instead.
- **Mimic the user journey.** Debugging a user flow? Set breakpoints along the path the code is expected to take. If `compute()` was expected to be called but never is, the bug is in the caller, not in `compute()`.
- **Never break inside library code** — break at the call site instead. Never use unconditional breakpoints in tight loops — use conditions.
- **Never evaluate an expression with side effects** unless intentionally testing a fix — `eval` that calls a mutating method corrupts the session. Stick to read-only access.
- **If the program exits before hitting a breakpoint**, move breakpoints earlier or restart with `--stop-on-entry` (small programs only — startup code is noisy in large projects; bisect instead).

## Worked examples

**Example 1 — ShopExample checkout returns the wrong total (local dev server).**
the user: "Checkout shows the wrong total, but only sometimes." Setup confirms `dap` and js-debug are present and starts the Next.js dev server under `dap` with a breakpoint at the total-calculation line. Observe stops there: locals show `items=[]` while the cart on screen is non-empty. Trace walks up the stack with `dap eval "items" --frame 1` — the caller passed an empty list because the cart loads after the total is computed. Origin frame found. Verify-close tests the fix expression (`cart loaded before total`) in `eval`, the code is edited, `dap restart` confirms the correct total at the same breakpoint. The live-session log records it all; the verdict ("fixed") is left to systematic-debugging's re-test gate, which runs the regression test.

**Example 2 — A script hangs and never returns.**
the user: "This script hangs and never returns." Setup starts it under `dap` with no breakpoint. Observe runs `dap pause` — the program stops inside `process()` at `worker.py:55` with `i=99999`. Trace runs `dap threads` (all threads waiting on one lock) and `dap eval "lock.locked()"` — the lock was never released. Origin found without a single print statement. Verify-close tests the fix, restarts, confirms the script completes.

**Example 3 — Out of scope, handled honestly.**
the user: "The ExampleApp blocker toggle does nothing on my phone." This skill does NOT start a `dap` session — there is no Android backend. Setup says so plainly and points to systematic-debugging with Android Studio's debugger and `adb logcat` instead. No `dap` command is run, no fake session is claimed.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file + full context.
- `muse.exec` — run `dap` commands (`dap debug`, `dap step`, `dap continue`, `dap eval`, `dap inspect`, `dap pause`, `dap restart`, `dap stop`, `dap break`, `dap threads`, `dap context`, `dap output`), check availability (`command -v dap`, `python3 -m debugpy --version`, `dlv version`), read logs.
- `muse.read` — read the failing code before setting breakpoints; trace the real execution path, never the remembered one.
- `browser.search` / `browser.open` — only for a known error message or a debugger-backend install problem: check the upstream docs, copy the URL verbatim, and say when it was checked. A web result never replaces a live observation.
- GitHub connector — read repo history and issues when the bug lives in a repo; never write, never paste a token.
- `muse.memory_search` — check whether this bug, or one like it, was already debugged for the user before repeating the work.

## Rules that never bend

- Understand before fixing. Observe before concluding. One hypothesis at a time. One change at a time.
- This skill never says "fixed". Only systematic-debugging's re-test gate says that, after the regression test, boundary tests, and full suite pass.
- Never install `dap` or any backend without the user's explicit approval for that install. Never run a piped installer (`curl ... | bash`) — show the command, say what it downloads and where it installs, and wait for approval.
- Never debug code the user did not name, never attach to a process the user did not name, never evaluate an expression with side effects outside a deliberate fix test.
- Never claim a live observation that was not shown by the debugger. Quote the stop output, don't summarise it from memory.
- Always run `dap stop` at the end of a session. A session left running is reported, with the reason.
- Never send anything outward (email, message, post) without the user's explicit approval for that send.
- No passwords or tokens in chat or in skill files, ever. No token is pasted to reproduce a bug; if a run needs a credential, the user supplies it through the approved sign-in flow.
- Report in the user's language: Bengali (Bengali script) for study and exam work, and for a bug report when he wrote it in Bengali; otherwise the language he used.

## Return contract

Return exactly this, nothing else:

- **Observed behaviour:** what the debugger showed, with stop locations and verbatim locals/stack lines.
- **Origin frame:** the frame where the wrong value first appeared, or "not found in this session".
- **Hypotheses:** the table from the live-session log, including killed ones.
- **Fix tested:** the fix expression tested in `eval` and its result, or "no fix tested in this session".
- **Verdict:** `observed` (live behaviour captured, origin found) or `not observed` (program exited before any breakpoint / backend failed — with what was tried) — never `fixed`.
- **Handoff:** what systematic-debugging should do next (which hypothesis is confirmed, which re-test to run), or "no handoff — observation only".
- **What was not checked:** anything the budgets cut off, any environment not observed (for example, observed locally but not on the live site).
- **Evidence paths:** the live-session log, and the hypothesis log when one exists.
