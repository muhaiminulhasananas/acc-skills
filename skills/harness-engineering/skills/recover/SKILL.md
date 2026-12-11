---
name: harness-engineering-recover
description: "Phase 4 of harness-engineering — recover from failure without losing the run: rollback to checkpoints, graceful degradation when a dependency is missing, salvage paths for partial results, and resume after compaction or interruption from the ledger alone."
---

# Recover (Harness Engineering, Phase 4)

Loops fail. The recover phase decides what survives a failure and how the run continues — or stops cleanly — instead of leaving a half-written state that the next agent misreads as finished work.

## Inputs

- The run contract, the ledger, and the checkpoints from the loop phase.
- The failure: crash, timeout, evaluator error, missing dependency, interruption, or compaction.

## Steps

1. **Classify the failure before acting.** Crash (process died, tool errored), timeout (deadline or per-item limit hit), evaluator error (the locked check itself failed), missing dependency (source unreadable, subagent unavailable, connector down), or interruption (human stop, compaction, session end). The class decides the path — a timeout is not retried like a rate limit, and a missing source is not debugged like a crash.
2. **Preserve state first, diagnose second.** Write the failure to the thread log with timestamp, item, attempt number, and the last known good state. Copy any partial output into the run directory under `partial/` — partial work is evidence, not garbage, and it is never presented as finished work.
3. **Roll back to the last checkpoint.** Restore the editable surface to the checkpoint recorded before the failed iteration. Verify the restore by reading the restored files — a rollback that is assumed is a rollback that may not have happened. Log the rollback with the checkpoint it restored.
4. **Apply the salvage path for the failure class:**

   | Failure | Salvage path |
   |---|---|
   | Crash mid-item | Restore checkpoint, retry the item once within budget, then discard and continue |
   | Timeout | Keep the partial output in `partial/`, log the timeout, move to the next item |
   | Evaluator error | Halt the loop, route to human review — never score items with a broken evaluator |
   | Source unreadable (e.g. HTTP 429 after backoff) | Mark the item PENDING RE-RESEARCH with the exact calls tried and errors seen; do not deliver it as complete |
   | Subagent unavailable | Run the remaining items inline in the same order with the same contracts |
   | Interruption / compaction | Stop, write the handover entry (step 5), resume from the ledger alone |

5. **Write the resume entry.** Before the agent stops for any reason, update the thread log with: current best candidate, evaluations completed with file paths, rejected candidates with reasons, open risks, and the exact next action. A run that cannot be resumed from its files alone has failed its durability gate (H3).
6. **Decide continue, degrade, or stop.** Continue when the failure is transient and budget remains. Degrade when a dependency is missing but the run can still produce honest partial value — for example, a daily briefing that reports "no briefing today, here is why" instead of inventing findings. Stop when the evaluator is broken, the budget is spent, or the failure repeats after the retry table is exhausted. A stopped loop is reported as a harness event with its cause, never hidden inside a success message.
7. **Verify the recovery.** After rollback or resume, re-run the cheapest deterministic check (validator script, file-existence check, ledger read) and confirm the run state matches the ledger. If they disagree, stop and report the disagreement.

## Return contract

Return to the orchestrator:

- `failure_class:` crash / timeout / evaluator error / missing dependency / interruption.
- `state_preserved:` log paths and partial-output paths written.
- `rollback:` checkpoint restored, with verification evidence.
- `salvage:` which path was taken, and what it produced.
- `resume_entry:` the thread-log entry written, with its path.
- `decision:` continue / degrade / stop, with the reason and the budget remaining.
- `unresolved:` anything the recovery could not settle, routed to human review.

## Rules

- Never present partial output as finished work. Partial output lives in `partial/` and is labeled partial.
- Never retry a failure past the contract's retry table. Exhausted retries mean stop or route to review, not a fourth attempt.
- Never resume from chat memory. Resume from the ledger and the files alone — if the files are not enough, say so and stop.
- Never silently degrade. A degraded run says what degraded, why, and what was not produced.
- Never discard a failed attempt's record. The rejected log is what stops the next agent from rediscovering the same failure.
