---
name: harness-engineering-loop
description: "Phase 2 of harness-engineering — run the loop itself: checkpoint, act, evaluate, log, keep or discard, with the fixed retry and backoff table, crash and timeout policy, and a ledger write at every step so the run survives compaction."
---

# Loop (Harness Engineering, Phase 2)

The loop is the repeating unit: checkpoint → act → evaluate → log → keep or discard. Every iteration writes to the ledger before the next one begins. An iteration that writes nothing is an iteration that cannot be audited, resumed, or rolled back.

## Inputs

- The run contract (`<run-dir>/RUN_CONTRACT.md`) from the design phase.
- The work queue: items to process, each with an owner file or target.
- The locked evaluator and the editable surface, as classified in the contract.

## Steps

1. **Read the contract and the ledger before the first iteration.** Confirm the queue, the budgets remaining, and the last recorded state. If the ledger and the contract disagree, stop and report the disagreement — never silently pick one.
2. **Checkpoint before acting.** Copy or commit the editable surface state for this item so rollback restores exactly this point. A checkpoint is a file, a git commit, or a dated copy in the run directory — state which one in the ledger entry.
3. **Act on one item only.** One hypothesis, one edit, one draft per iteration. Batching several changes into one iteration makes the evaluation meaningless: when it fails, no one knows which change failed.
4. **Run the locked evaluator.** The evaluator is the file named in the contract. If the evaluator itself errors, that is a crash state, not a failed item — log it, do not score the item.
5. **Log the result immediately, in the append-only results log.** Item, attempt number, evaluator output (per dimension, never only an aggregate), keep/discard verdict, timestamp. Then append failures and rejections to the rejected log with enough detail that the next agent does not rediscover them.
6. **Keep or discard by the contract's rule, then roll back on discard.** A discarded attempt restores the checkpoint from step 2. A kept attempt becomes the new checkpoint. Never keep a failed attempt "for now" — that is how complexity accretes.
7. **Apply the retry/backoff table on failure.** Transient failures (rate limits, network errors, tool timeouts) follow the table below. Permanent failures (invalid input, missing source, failed gate) are not retried — they are discarded or routed to review.

   | Failure class | Retries | Backoff | Then |
   |---|---|---|---|
   | HTTP 429 / rate limit | 3 | 60s, 150s, 300s | Stop, report PENDING, preserve state |
   | Network / tool timeout | 2 | 60s, 180s | Discard item, log, continue to next item |
   | Evaluator crash | 1 | 60s | Route to human review, halt the loop |
   | Invalid input / missing source | 0 | — | Discard or route to review, never retry |
   | Subagent failure / no handoff | 1 re-dispatch | — | Run inline, log the degradation |

8. **Check the stop condition at the end of every iteration.** Queue empty, metric met, attempt cap hit, deadline reached, or human stop — whichever fires first ends the loop. Check the wall clock against the contract deadline; a loop that never checks the clock never stops.
9. **Write the iteration summary to the thread log** (`THREAD.md` or `PROGRESS.md`): best current candidate, attempts used, budget remaining, next action, blockers. This is the file the next agent reads after compaction.

## Return contract

Return to the orchestrator:

- `iterations:` count completed, per item.
- `kept:` items kept, with file paths and evaluator scores per dimension.
- `discarded:` items discarded, with reasons and log paths.
- `budget_remaining:` attempts, retries, and time left per the contract.
- `stop_reason:` which stop condition fired (or `still_running` with the next action).
- `ledger_paths:` thread log, results log, rejected log.
- `failures:` any failure class hit, retries spent, and what remains unresolved.

## Rules

- Never run an iteration without a checkpoint first.
- Never retry a permanent failure. Retrying a bad input three times wastes budget and teaches nothing.
- Never let the agent edit the evaluator, the rubric, or the contract mid-loop. A proposed change to a locked surface is logged and applied to the next run, never the current one.
- Never claim an iteration happened without a ledger entry. No entry, no iteration.
- Never continue past the attempt cap or the deadline because "one more try might work". The cap is the design; breaking it is a harness failure, reported as one.
- When subagents are unavailable, run the remaining items inline in the same order with the same contracts — the loop degrades, it does not stop silently.
