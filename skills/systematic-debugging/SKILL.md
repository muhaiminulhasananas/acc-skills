---
name: systematic-debugging
description: "Use when a bug, test failure, crash, build failure, flaky or timing-dependent test, performance problem, or unexpected behaviour appears — in code, an app, or a deployed site — and the cause is not yet proven. Runs a fixed six-step method (reproduce, isolate, hypothesize, test, fix, verify) that traces the fault backward to its source, with a written hypothesis log, boundary tests, and a hard gate: never claim fixed without a passing re-test. Do NOT use for a one-line fix whose cause is already proven by a passing test, for a feature request with no broken behaviour, or to guess a fix without investigating first."
---

# Systematic Debugging (Muse)

Find the root cause before attempting any fix — then prove the fix with a re-test before claiming anything is done.

## The iron law

```
NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST
NO "FIXED" WITHOUT A PASSING RE-TEST
```

Violating either line is violating the spirit of debugging. A symptom patch dressed up as a fix is a failure, even when the symptom disappears.

## When to use

- A bug, crash, test failure, build failure, or unexpected behaviour appears — in the ExampleApp Kotlin/Android app, in ShopExample web work on Vercel, or in any other code the user owns.
- A performance problem or an integration issue — a slow screen, a call that times out, two services disagreeing. The same phases apply; the "bug" is the wrong timing or the wrong value crossing a boundary.
- A previous fix did not work, or several fixes have already been tried.
- The issue seems simple. Simple bugs have root causes too, and guessing at them costs more time than investigating them.
- The user says "it worked before" or "it only happens sometimes" — intermittent bugs need this method most.
- Under time pressure, when "one quick fix" feels obvious, or when someone wants it fixed now. Emergencies make guessing tempting, and guessing is slowest when the clock is running.

## When NOT to use

- A one-line fix whose cause is already proven (a typo caught by the compiler, a test that names the exact line) — fix it, run the test, say what you did.
- A feature request or a change with no broken behaviour — that is building, not debugging; use superpowers instead.
- A live outage that needs an immediate rollback first — roll back, restore service, then run this method on the cause.
- Guessing a fix without investigating. If the urge is to "try changing this and see", run Phase 1 instead.

## How it relates to superpowers

Superpowers carries a short `systematic-debugging` sub-skill for debugging *inside* a build. Use **this standalone skill** when debugging is the whole task — a bug report arrives, a test fails, something broke and nobody knows why. Use the superpowers sub-skill only when a bug appears mid-build and the build phases are already running.

## Fixed budgets — the deterministic spine

| Budget | Value | When it is spent |
|---|---|---|
| `MAX_REPRO_ATTEMPTS` | 5 | Reproduction attempts in Phase 1. After 5 failed attempts, stop and report "not reproduced" with the attempts logged — never claim a cause for a bug you cannot trigger. |
| `MAX_HYPOTHESES` | 5 | Hypotheses tested in one round (Phase 3). After 5 killed hypotheses, stop, re-run Phase 2 with wider evidence, and say so — never keep guessing. |
| `MAX_FIX_ATTEMPTS` | 3 | Fix attempts without re-isolation. After 3 failed fixes, stop and check the architecture signals (fix-verify step 5): if each fix revealed a new problem in a different place, discuss the architecture with the user before any fourth fix; otherwise return to Phase 2 — the isolation was wrong, not the effort. |
| `MIN_BOUNDARY_TESTS` | 2 | Boundary tests per fix in Phase 4: one edge input, one adjacent-component check. A fix with zero boundary tests is unverified. |
| `MIN_REGRESSION_TESTS` | 1 | One regression test that fails without the fix and passes with it. No regression test, no "fixed". |

Every budget is a stop condition, not a suggestion. Hitting a budget is a result: report it, with the log, and say what happens next.

## Phases — one subagent per phase

Six steps, grouped into four phases — hypothesize and test share one phase, fix and verify share one:

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Reproduce | `skills/reproduce/SKILL.md` | Trigger the bug reliably, capture exact error text, stack trace, steps, environment, and logs; build the smallest reproduction; persist the evidence file |
| 2. Isolate | `skills/isolate/SKILL.md` | Narrow the scope: what changed, smallest triggering input, which component fails versus which one reports it; read the code and trace the real execution path |
| 3. Hypothesize + Test | `skills/hypothesize-test/SKILL.md` | One hypothesis at a time, written in the hypothesis log, each killed or confirmed by the smallest possible experiment; never two changes at once |
| 4. Fix + Verify | `skills/fix-verify/SKILL.md` | Fix the root cause only; regression test (fails without, passes with); boundary tests; full suite green; the re-test gate decides the verdict |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents do not inherit context, so the brief carries the bug report, the repo or project paths, the evidence file path, and today's date). Phases run in order: reproduce → isolate → hypothesize-test → fix-verify. A phase's "success" report is never evidence on its own — read the files it wrote (evidence file, hypothesis log, test output) before dispatching the next phase.

## The hypothesis log — the one artefact every run produces

Path: `~/workspace/debug/<slug>/hypothesis-log.md`, created in Phase 1, appended in every later phase. One row per hypothesis, no exceptions:

| # | Hypothesis | Because (evidence) | Test (smallest experiment) | Result | Verdict |
|---|---|---|---|---|---|
| H1 | "The blocker toggle reads the stale partner email because the cached value is never invalidated" | Log line shows old address after partner change | Toggle blocker off/on with new partner saved; read logcat | Toggle still reads old address | KILLED |
| H2 | "The toggle reads from Firestore before the local cache write lands" | ... | ... | ... | CONFIRMED |

Rules for the log:

- One hypothesis at a time. A second hypothesis starts only after the first has a verdict.
- A hypothesis with no test is a guess — refine it until it is testable, or drop it.
- Killed hypotheses stay in the log. Killed hypotheses are progress, not wasted time — they stop the next person from re-testing them.
- The log is the evidence for the final report. A fix with no log entry linking it to a confirmed hypothesis is an unproven fix.

## The re-test gate — the verdict rule

Before the word "fixed" is used anywhere — in chat, in a commit message, in a report — all five checks must pass:

1. The exact reproduction steps from Phase 1 now produce the correct behaviour.
2. The regression test fails on the code without the fix and passes with it.
3. `MIN_BOUNDARY_TESTS` (2) boundary tests pass.
4. The full test suite (or, for a web deploy, the build plus the affected pages) is green.
5. The hypothesis log shows the confirmed hypothesis the fix addresses.

If any check fails, the verdict is "not fixed yet" and the report says which check failed and what happens next. There is no partial "fixed".

## Evidence and log checks

- Read error messages in full. Stack traces, line numbers, file paths, error codes — copy them into the evidence file verbatim, never paraphrased from memory.
- Check the logs the system actually wrote: `adb logcat` for the Android app, Vercel deployment and function logs for ShopExample web, `./gradlew` output for builds. A claim about what happened with no log line behind it is an opinion.
- Check what changed recently: `git log` / `git diff` on the repo, recent deploys, recent dependency or config changes. "It worked before" means something changed — find it.
- Never reason from what you remember the code doing. Open the failing code with `muse.read` and trace the execution path that actually runs.

## Red flags — stop and return to Phase 1

If you catch yourself thinking any of these, stop. Return to Phase 1.

- "Quick fix for now, investigate later"
- "Try changing X and see if it works"
- "Add several changes, run tests"
- "Skip the test, I'll verify by hand"
- "It is probably X, let me fix that"
- "I don't fully understand but this might work"
- "Pattern says X but I'll adapt it differently"
- "Here are the main problems:" — followed by fixes with no investigation
- Proposing solutions before tracing the data flow
- "One more fix attempt" — when 2 or more fixes already failed
- Each fix reveals a new problem in a different place

All of these mean the same thing: the method was skipped. Go back to Phase 1.

## Common rationalizations

| Excuse | Reality |
|---|---|
| "Issue is simple, no process needed" | Simple issues have root causes too. Process is fast for simple bugs. |
| "Emergency, no time for process" | Systematic debugging is faster than guess-and-check thrashing. |
| "Try this first, then investigate" | The first fix sets the pattern. Do it right from the start. |
| "I'll write the test after confirming the fix" | Untested fixes do not stick. Test first proves it. |
| "Several fixes at once saves time" | Nobody can tell which change worked. It causes new bugs. |
| "Reference too long, I'll adapt the pattern" | Partial understanding guarantees bugs. Read it completely. |
| "One more fix attempt" (after 2+ failures) | 3+ failures point at the architecture, not at the next fix. |

## When the user says the approach is wrong

Watch for his redirections — "stop guessing", "it still does not work", "think harder", "are we stuck?" Each one means an assumption went unverified or the method was skipped somewhere. Do not defend the last fix. Stop, return to Phase 1, and say what will be checked differently this time.

## When the cause is genuinely outside the code

If the investigation proves the cause is environmental, timing-dependent, or external — a flaky network, an outside service, a device quirk — the run is still complete:

1. Document everything that was investigated, in the evidence file.
2. Add handling: a retry, a timeout, or a clear error message.
3. Add monitoring or logging so the next occurrence can be investigated.

But 95% of "no root cause" cases are incomplete investigation. The budgets must be exhausted first, and "environmental" is never the first verdict.

## Supporting techniques

These reference files extend the four phases; read the one the bug needs:

- `references/root-cause-tracing.md` — trace a bug backward through the call chain to the original trigger, with stack-trace instrumentation and a test-pollution bisection script.
- `references/defense-in-depth.md` — after the fix, validate at every layer the bad data passes through, so the bug becomes structurally impossible.
- `references/condition-based-waiting.md` — for flaky, timing-dependent bugs: wait for the condition, never for a guessed delay.

## Worked examples

**Example 1 — ExampleApp: blocker toggle does nothing.**
the user: "I tap the blocker toggle and nothing happens." Phase 1 reproduces it on the test phone: toggle tapped three times, no state change, logcat shows no call to the blocking service. Phase 2 isolates: the toggle writes to a ViewModel state that the service never observes; the service reads a different flag. Phase 3 logs H1 ("service reads the wrong flag") and confirms it with a one-line log statement. Phase 4 fixes the flag the service reads, adds a regression test (toggle on → service active; toggle off → service inactive), plus boundary tests (toggle with partner approval pending; toggle after app restart). Verdict: fixed, with the re-test output quoted.

**Example 2 — ShopExample: checkout fails only on the live site.**
the user: "Checkout works locally but fails on Vercel." Phase 1 reproduces on the live URL and captures the exact error from the Vercel function log. Phase 2 isolates: the failing call uses an environment variable that exists locally but is missing in the Vercel project settings. Phase 3 logs H1 ("missing env var on Vercel") and confirms it by comparing `vercel env ls` output against the local `.env` keys. Phase 4 sets the variable in Vercel, redeploys, re-runs the checkout on the live URL, and adds a boundary test (checkout with an empty cart; checkout with a slow network). Verdict: fixed, with the live re-test quoted.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file + full context.
- `muse.read` — read the failing code, the stack trace, the config; trace the real path.
- `muse.exec` — run the reproduction, run tests (`./gradlew test`, `npm test`, `vercel build`), read logs (`adb logcat`, Vercel logs), inspect history (`git log`, `git diff`, `git bisect`).
- `browser.search` / `browser.open` — only for a known error message or library bug: check the upstream issue or changelog, copy the URL verbatim, and say when it was checked. A web result never replaces a local reproduction.
- GitHub connector — read repo history and issues when the bug lives in a repo; never write, never paste a token.
- `muse.memory_search` — check whether this bug, or one like it, was already debugged for the user before repeating the work.

## Rules that never bend

- Understand before fixing. Reproduce before hypothesising. One hypothesis at a time. One change at a time. Test before claiming.
- Never try several fixes at once: if the problem goes away, nobody knows which change fixed it, and the next bug will be undebuggable.
- Never attempt a fourth fix without the architecture check (fix-verify step 5) and a word with the user first.
- Never claim a root cause without the evidence file and the hypothesis log behind it. "Probably" is not a root cause.
- Never claim "fixed" without the five re-test gate checks passing. Say "not fixed yet" plainly when they do not.
- Never edit code the task did not name, never delete logs or evidence to make a failure disappear, never send anything outward (email, message, post) without the user's explicit approval for that send.
- No passwords or tokens in chat or in skill files, ever. No token is pasted to reproduce a bug; if a reproduction needs a credential, the user supplies it through the approved sign-in flow.
- Report in the user's language: Bengali (Bengali script) for study and exam work, and for a bug report when he wrote it in Bengali; otherwise the language he used.

## Return contract

Return exactly this, nothing else:

- **Verdict:** `fixed` (all five gate checks passed) or `not fixed yet` (which check failed) or `not reproduced` (after `MAX_REPRO_ATTEMPTS`) or `root cause unknown` (after `MAX_HYPOTHESES` killed).
- **Root cause:** one sentence, with the evidence file path and the log lines that prove it. If unknown, say so plainly.
- **Hypothesis log:** the full table from `~/workspace/debug/<slug>/hypothesis-log.md`, including killed hypotheses.
- **Fix:** the exact files changed and what changed in each; nothing else changed.
- **Verification:** the regression test result (fails without / passes with), the boundary test results, the full suite result — with commands run and their output quoted, not summarised.
- **What was not checked:** anything the budgets cut off, any environment not re-tested (for example, tested on emulator but not on the real phone).
- **Evidence paths:** the evidence file and the hypothesis log, as workspace paths.
