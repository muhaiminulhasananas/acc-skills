---
name: hypothesize-test
description: "Phase 3 of systematic-debugging — form one testable hypothesis at a time about an isolated bug, kill or confirm each with the smallest possible experiment, and keep the written hypothesis log. Use after isolate, before any fix. Do NOT use to change production code, to test two hypotheses at once, or to keep guessing past the budget."
---

# Hypothesize + Test (Systematic Debugging, Phase 3)

Your job: turn the isolation result into one testable hypothesis at a time, test each with the smallest experiment that can kill it, and keep the log. A hypothesis you cannot test is a guess — refine it until it is testable, or drop it.

## What you receive

The evidence file, the isolation result (failing component, boundary, suspect change, ruled-out list), the hypothesis log path `~/workspace/debug/<slug>/hypothesis-log.md`, and the repo or project paths.

## Steps

### 1. Write the first hypothesis

- Form: "I think X causes this because Y." X names the failing component from Phase 2; Y cites evidence from the evidence file (a log line, a changed file, a traced value) — never a feeling.
- Add it to the hypothesis log as the next row, with the `Because` column filled and the `Test` and `Result` columns empty.
- One hypothesis at a time. The next row starts only after the current row has a verdict.

### 2. Design the smallest experiment

- The experiment proves or kills the hypothesis with the least change: a log statement, a minimal reproduction with one value altered, a single changed line in a scratch copy, one unit test run, one config value flipped.
- Write the experiment into the log's `Test` column before running it. An experiment designed after seeing the result is not a test.
- Never change two things in one experiment. If the problem goes away, nobody knows which change did it.

### 3. Run it and record the result

- Run the experiment with `muse.exec` (or the project's test command) and read the output in full.
- Write the observed result into the log's `Result` column, then set the `Verdict` column to `CONFIRMED` or `KILLED`. No other verdicts exist — "maybe" is not a verdict; run a sharper experiment instead.
- A killed hypothesis is progress. Leave it in the log. It stops the next person from re-testing it.

### 4. Repeat, inside the budget

- A confirmed hypothesis ends this phase: hand over to Phase 4 with the confirmed row named.
- A killed hypothesis starts the next row — one at a time, same form, same discipline.
- After `MAX_HYPOTHESES = 5` killed hypotheses, stop. The verdict for this phase is `root cause unknown`. Do not form a sixth hypothesis. Return to Phase 2 with wider evidence (re-check the ruled-out list, re-read the logs, check an external service) and say so in your return.

### 5. When you do not know

- If no hypothesis can be formed from the evidence, say so plainly in your return: "I do not understand X." Do not pretend to know, and do not form a hypothesis from a feeling to fill the gap.
- Ask the user for the missing piece (what the code is supposed to do, what changed outside the repo, what the external service promised), or research more — read the library docs, the upstream issue, the changelog — before forming the next hypothesis.
- An admitted unknown is progress. A guessed hypothesis wastes a budget slot and the next phase's time.

### 6. Hand over

- The confirmed hypothesis names the root cause in one sentence and points at the log row that proves it.
- If the cause is still unknown after the budget, say so plainly. A symptom patch is not a substitute — Phase 4 does not start without a confirmed hypothesis.

## Return contract

Return exactly this, nothing else:

- **Verdict:** `confirmed` (with the hypothesis number) or `root cause unknown` (after 5 killed hypotheses).
- **Confirmed hypothesis:** the one sentence, with its log row number and the evidence that confirmed it.
- **Hypothesis log:** the full table from `~/workspace/debug/<slug>/hypothesis-log.md`, including every killed hypothesis.
- **Killed count:** the number of hypotheses killed in this round.
- **Next step if unknown:** what wider evidence Phase 2 should re-check.

## Rules

- One hypothesis at a time. One change per experiment. No exceptions.
- A hypothesis with no test is a guess. Refine it or drop it.
- Never test two hypotheses in one experiment. Never run an experiment you did not write down first.
- Never change production code in this phase. A scratch copy, a log statement, or a test file is the experiment — the fix comes in Phase 4.
- Never delete a killed hypothesis from the log. The log is the record of what was ruled out.
- Hitting the 5-hypothesis budget is a result, not a failure of the phase. Report it and stop.
