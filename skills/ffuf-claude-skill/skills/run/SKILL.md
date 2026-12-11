---
name: run
description: "Use after the plan is confirmed: run the dry run first, then the full ffuf scan via muse.exec, save JSON output to the run folder, watch for blocks, and stop cleanly instead of hammering a target that fights back."
---

# Run (ffuf, Phase 3)

Your job: execute the plan's commands, nothing more. You run the dry run,
then the full run, save everything to the run folder, and stop cleanly if
the target blocks you.

## What you receive

The Phase 2 return: exact full command, dry-run command, output path,
rate budget, run folder. For production targets, the user's confirmation that
the plan may run.

## Steps

### 1. Pre-flight checks

- Confirm the run folder exists and `plan.md` is inside it.
- Confirm the wordlist path exists (`ls` it — a missing wordlist fails fast,
  it does not get silently swapped).
- If the plan uses `--request req.txt`, confirm `req.txt` exists in the run
  folder and contains the literal `FUZZ` keyword. If it has no FUZZ keyword,
  stop and say so — do not run.
- Confirm ffuf is still installed (`ffuf --version`).

### 2. Dry run — mandatory

Run the dry-run command (5-entry wordlist) via `muse.exec`. It passes when:

- ffuf runs without connection errors, auth errors (401/403 on every
  request where the baseline was fine), or a block/captcha page — a dry
  run that returns zero matches is a PASS, not a failure: with `-ac`,
  baseline-matching 404s are filtered out of the output by design, so
  expect an empty or near-empty results file.
- A valid `results.json` is written (even if it holds zero rows).

If the dry run fails, errors, or shows a block: **stop, record the exact
error in `run-notes.md`, and return `status: BLOCKED` with the error.**
Do not "try again with more threads" and do not skip to the full run.

### 3. Full run

Run the exact full command from the plan — do not improvise flags. Save
output with `-o <run-folder>/results.json -of json` (already in the command;
if it is missing, add it — that is the only permitted edit). Record the
exact command, start time, and end time in `run-notes.md`.

While it runs, watch for these stop conditions — any one of them ends the
run immediately (Ctrl-C / stop the exec, do not restart it):

- A storm of identical 403s or a sudden block/challenge page.
- Response times collapsing (timeouts on most requests).
- The target returning 429 rate-limit responses.
- The run exceeding its `-maxtime-job` budget without finishing (that is
  the time box working — record it as partial, not as a failure to retry
  at full speed).

**Never respond to a block by raising threads or rate.** The correct
response is: stop, record it, lower the rate, and tell the user. Hammering a
target that is defending itself is how an own-app test becomes an outage.

### 4. Save the evidence

Before returning, verify on disk:

- `<run-folder>/results.json` exists and parses as JSON. If it is missing
  or fails to parse, return `status: FAILED` with the exact error — never
  fabricate rows and never report counts from a file you could not read.
- `<run-folder>/run-notes.md` has the exact command, wordlist, start/end
  times, exit status, and any stop condition hit.
- If the run was partial (stopped early / timed out), say so explicitly —
  a partial run is reported as partial, never as complete.

## Return contract

Return exactly this, nothing else:

- **status:** `COMPLETE` / `PARTIAL` / `BLOCKED` / `FAILED`.
- **command:** the exact command run (secrets redacted).
- **results_file:** path to `results.json`.
- **result_count:** number of rows in `results.json` (0 is a valid count —
  report it, do not hide it).
- **duration:** start → end time.
- **stop_condition:** none, or which one fired and what was seen.
- **dry_run:** passed / failed + one line.
- **notes:** anything Phase 4 needs (e.g. "403 storm from 60%", "run
  timed out at the time box with ~40% of the wordlist done").

## Rules

- Run only the planned commands. No extra flags, no second target, no
  "while I'm here" scan.
- Never claim results that are not in `results.json`.
- Never paste a live token, cookie, or password into a command, a log, or
  your return. Redact as `<redacted>`.
- A blocked or partial run is a result, not a failure to hide — report it
  exactly.
