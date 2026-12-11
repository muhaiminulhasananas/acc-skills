---
name: reproduce
description: "Phase 1 of systematic-debugging — trigger the reported bug reliably, capture the exact error text, stack trace, steps and environment, and persist the evidence file before any cause is guessed. Use at the start of every debugging run. Do NOT use to propose a cause, to change code, or to skip ahead to a fix."
---

# Reproduce (Systematic Debugging, Phase 1)

Your job: trigger the bug reliably and capture the evidence. You propose no cause and change no code. If you cannot reproduce it, that is a result — report it and stop.

## What you receive

The bug report in the user's words, the repo or project paths, the environment where it was seen (phone model, emulator, live Vercel URL, local dev), and today's date.

## Steps

### 1. Create the run folder and the evidence file

- Run folder: `~/workspace/debug/<slug>/`, where `<slug>` is a short kebab-case name for the bug (for example `blocker-toggle-dead`, `shop-example-checkout-live-only`).
- Evidence file: `~/workspace/debug/<slug>/evidence.md`. Create it now, with these headings: `Bug report (verbatim)`, `Environment`, `Reproduction steps`, `Observed behaviour`, `Expected behaviour`, `Error text (verbatim)`, `Log lines`, `Attempts`.
- Hypothesis log: `~/workspace/debug/<slug>/hypothesis-log.md`. Create it now with the table header from the main skill; it stays empty until Phase 3.

### 2. Record the environment exactly

Write into the evidence file: app or site version, commit or deploy (run `git log -1 --oneline` in the repo, or note the Vercel deployment id), device or browser, OS, network conditions, account or state the bug needs (logged in, partner saved, cart non-empty). A reproduction without an environment is not repeatable.

### 3. Reproduce the bug, up to `MAX_REPRO_ATTEMPTS = 5`

- Follow the reporter's steps exactly, once, and record what happened.
- If it does not trigger, vary one thing at a time — one different input, one different order, one different state — and record each attempt in the `Attempts` section with its result.
- Capture the exact error text and the full stack trace verbatim. Copy, never paraphrase from memory.
- Pull the logs the system actually wrote: `adb logcat` for the Android app, Vercel deployment and function logs for ShopExample web, `./gradlew` or `npm` output for builds. Paste the relevant lines into the evidence file with the command that produced them.
- After 5 failed attempts, stop. The verdict for this phase is `not reproduced`. Do not keep trying, do not guess a cause.

### 4. If the system has several components, instrument the boundaries

When the bug crosses components (app → service → database, CI → build → signing, web client → API → Vercel function), a single log line cannot show where it breaks. Before analysing why, gather evidence showing where:

- For each component boundary, log what data enters the component and what data exits it.
- Verify environment and config propagation at each layer (the value the caller sent is the value the callee received).
- Check the state at each layer (flags, caches, stored values) — write each check and its result into the evidence file.
- Run once, read the boundary logs, and name the first layer whose output is wrong. That layer is where Phase 2 starts; the layers after it only report.

### 5. Build the smallest reproduction

- Once it triggers, shrink it: remove steps, simplify the input, drop unrelated state until removing one more thing makes the bug disappear. The last version that still triggers is the minimal reproduction.
- Write the minimal reproduction as a numbered list in the evidence file, with the exact input values.
- If the bug is intermittent, record the trigger rate (for example, "triggered 3 times in 5 attempts") and the conditions that made it more likely. An intermittent bug with a measured rate is reproducible enough to continue; an unmeasured one is not.

### 6. Hand over, with no cause guessed

- Do not write a cause anywhere in the evidence file. The `Observed behaviour` section states what happened; the cause belongs to Phase 3.
- If the bug reproduces, the verdict is `reproduced` and Phase 2 starts from the minimal reproduction.

## Return contract

Return exactly this, nothing else:

- **Verdict:** `reproduced` or `not reproduced` (after 5 attempts).
- **Minimal reproduction:** the numbered steps and exact inputs, or the attempt log when not reproduced.
- **Observed vs expected:** one line each, copied from the evidence file.
- **Error text:** the exact error and stack trace, or "no error text — silent failure" with the log lines that show the silence.
- **Trigger rate:** for intermittent bugs, the count (for example, 3 in 5 attempts).
- **Evidence path:** `~/workspace/debug/<slug>/evidence.md`.

## Rules

- Never change code in this phase. Never propose a cause in this phase.
- Never paraphrase an error message. Copy it verbatim or say it was not captured.
- A log claim with no log line behind it is an opinion — paste the line.
- Hitting the 5-attempt budget is a result, not a failure of the phase. Report it and stop.
