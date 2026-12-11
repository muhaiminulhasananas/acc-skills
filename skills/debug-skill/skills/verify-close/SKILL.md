---
name: verify-close
description: "Phase 4 of debug-skill — test a proposed fix expression against live state with eval, restart to confirm end-to-end, finish the live-session log, hand the verdict to systematic-debugging, and always stop the dap session. Use after trace has found an origin frame. Do NOT use to declare anything fixed — only systematic-debugging's re-test gate says that."
---

# Verify + Close (Debug Skill, Phase 4)

Your job: test the fix against live state, confirm it end to end, close the session cleanly, and hand the run over. You test; you do not declare.

## What you receive

The live-session log with its origin frame, the proposed fix (or "no fix proposed"), the session name, and today's date.

## Steps

### 1. Test the fix expression against live state — before editing code

While still paused at the bug, use `eval` to test the proposed fix expression against the live state. If it works in `eval`, it will work in code:

```bash
dap eval "<fixed expression>"     # for example, the guarded value, the corrected computation
```

- Log the expression and its exact result.
- If the expression does not produce the correct value in `eval`, the fix is wrong — do not edit the code. Go back to Phase 3 with the new information.
- This `eval` is the one deliberate exception to the read-only rule: it tests a fix, so it may compute the fixed value — but it must not mutate program state (no calls that write, send, or delete).

### 2. Edit, restart, confirm end to end

1. Apply the fix to the code (only the files the run named — nothing else).
2. `dap restart` — re-runs with the same args and breakpoints, a fast feedback loop. At most `MAX_RESTARTS = 3` per session.
3. Re-run the same scenario and observe the correct behaviour **at the same breakpoint where the bug was found**. Do not trust a fix until the correct behaviour was observed at that exact breakpoint.
4. Log the restart output and the confirming stop verbatim.

If the fix does not hold at the same breakpoint, the verdict is "fix did not hold in live observation" — log it, and hand back to systematic-debugging with the new observation. Do not try a second fix in this phase; a second fix attempt belongs to a new trace, not to a closing phase.

### 3. Finish the live-session log

Complete every section:

- `Target`, `Hypothesis`, `Stops`, `Probes`, `Killed hypotheses`, `Origin frame` — all filled, or marked "not found in this session" with what was tried.
- `Cleanup` — `dap stop` run, session ended, or "session left running — why".
- If a systematic-debugging hypothesis log exists for this bug, copy the confirmed hypothesis number into it (or note it in the handoff below) — one bug, one numbering.

### 4. Hand over to systematic-debugging — the verdict rule

This skill never says "fixed". The handoff states what was observed and what systematic-debugging must still prove:

- **Confirmed hypothesis:** the hypothesis number and the observation that confirmed it.
- **Fix tested:** the expression, its `eval` result, and the restart observation.
- **Still to prove (systematic-debugging's re-test gate):** the regression test (fails without the fix, passes with it), the 2 boundary tests, and the full suite green. None of those are this skill's job.
- **What was not checked:** anything the budgets cut off, any environment not observed (for example, observed locally but not on the live site).

If no fix was proposed in this run, the handoff is observation-only: origin frame, hypotheses, and what to try next.

### 5. Always stop the session

```bash
dap stop
```

The `dap` session is usually terminated automatically when the program exits or after an idle timeout — do not rely on that. When the app was not closed cleanly (for example, it was killed mid-debug), terminate it manually with `dap stop`. If the session is left running for a stated reason (a long-running server the user asked to keep up), write the reason in the log's `Cleanup` section and say so in the return.

## Return contract

Return exactly this, nothing else:

- **Observed behaviour:** what the debugger showed, with stop locations and verbatim locals/stack lines.
- **Origin frame:** the frame where the wrong value first appeared, or "not found in this session".
- **Hypotheses:** the table from the live-session log, including killed ones.
- **Fix tested:** the fix expression tested in `eval` and its result, plus the restart observation — or "no fix tested in this session".
- **Verdict:** `observed` (live behaviour captured, origin found) or `not observed` (program exited before any breakpoint / backend failed — with what was tried). Never `fixed`.
- **Handoff:** what systematic-debugging should do next (confirmed hypothesis number, which re-test to run), or "no handoff — observation only".
- **What was not checked:** anything the budgets cut off, any environment not observed.
- **Evidence paths:** the live-session log, and the hypothesis log when one exists.

## Rules

- Never say "fixed" in this phase — in chat, in a commit message, or in the log. The word belongs to systematic-debugging's re-test gate.
- Never try a second fix in this phase. One fix test, one restart confirmation, then hand over.
- Never leave a session running without writing why in the log.
- Never edit code the run did not name. Never send anything outward without the user's explicit approval for that send.
- No passwords or tokens in chat or in skill files, ever.
