---
name: run-verify
description: "Phase 2 of verification-before-completion: run every proof command fresh and complete, read the full output, and adjudicate each claim VERIFIED, FAILED, or UNVERIFIED. Use after the identify phase has named the claims and their proof commands."
---

# Run + Verify — Phase 2 of Verification Before Completion

Run every proof command fresh, read the full output, and adjudicate each
claim. Running is not verifying: a command that was started but whose
output was never read proves nothing, and a command that ran yesterday
proves nothing today.

## Input

- The identify phase's return: the claims table with proof commands,
  the no-proof list, and the partial-proof notes.
- The main skill's verification checklist per work type.

## Steps

1. **Run every proof command fresh and complete.** Use `muse.exec` for
   test/build/lint commands and `curl`/hash checks, `muse.read` for
   file read-backs and diffs, `browser.open` for live URLs and cited
   sources. Run the FULL command — no `--only`, no partial suite, no
   skipping the slow part. Run it now, in this session, on the current
   state of the work.
2. **Read the full output.** Exit code, failure count, every line that
   matters. For tests: the pass/fail counts. For builds: the exit code.
   For a file read-back: every page/section the task touched. For a live
   URL: the status and the content actually served. For a diff: the
   changes themselves, not the agent's summary of them.
3. **Adjudicate each claim** against the checklist row for its work type:
   - **VERIFIED** — the output meets the row's "Requires" column in full.
     Quote the evidence: command, exit code, counts.
   - **FAILED** — the output contradicts the claim. State the actual
     status with the evidence. Never soften it.
   - **UNVERIFIED** — the proof could not run, ran only partially, or
     covered only part of the claim. Name the blocker or the uncovered
     part. A blocked check is never a pass.
4. **Regression tests get the red–green cycle.** A regression test is
   VERIFIED only after: run with the fix (pass) → revert the fix → run
   (MUST FAIL) → restore the fix → run (pass). A test that passes once
   without the red step is UNVERIFIED.
5. **Subagent work gets independent inspection.** Read the diff and the
   files on disk yourself; re-run the agent's key checks where they
   matter. The agent's report is input, never evidence.
6. **Never quote secrets.** If a proof command prints a token, password,
   or other secret, quote only the exit code and counts — never the
   secret itself.

## Return schema

```markdown
## Run + verify — <task>

### VERIFIED
- <claim> — `<proof command>` → exit <code>, <counts> — "<quoted output line>"

### FAILED
- <claim> — `<proof command>` → exit <code>, <counts> — actual status: <what is really true>

### UNVERIFIED
- <claim> — <blocker / uncovered part> — proof attempted: <what was tried>

### Evidence log
- `<command>` → exit <code> — <one-line summary of full output>
  (one line per proof command run, in order)
```

## Rules

- A proof command that was not run is UNVERIFIED, not "probably fine".
- A proof command that errored, timed out, or was rate-limited is
  UNVERIFIED — report the error, do not retry endlessly, and do not
  treat the retry budget as evidence.
- Partial output is partial evidence: the claim is UNVERIFIED for the
  uncovered part, and the report must say which part that is.
- Never write a claim into VERIFIED on the strength of a previous run,
  a subagent's word, or your confidence.
- Do not write the completion report in this phase. Adjudication only.
