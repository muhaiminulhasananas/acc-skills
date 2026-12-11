---
name: multi-agent-patterns-recover
description: Phase 5 of multi-agent-patterns — handle workers that ended partial, failed, conflicted, blocked, or no-return with one narrowed retry, a reroute, or an honest undone report, and close the run ledger.
---

# Recover (Multi-Agent Patterns, Phase 5)

A run is not finished until every worker has a state and a disposition.
This phase runs only when phase 4 left a worker non-done. A clean run
skips it.

## Inputs

- `ledger.md`, `plan.md` (failure plan), the non-done workers' briefs
  and returns, the merged result from phase 4.

## Steps

1. **Classify every non-done worker** into exactly one state:
   **partial** (some deliverable on disk, remainder unfinished),
   **failed** (error, no usable deliverable), **conflicted** (its
   changes clash with another worker's), **blocked** (missing input it
   cannot produce itself), or **no-return** (never reported back).
   Check the files on disk for a no-return worker before classifying —
   a worker that finished without reporting may still have a
   deliverable on disk.
2. **Apply the disposition per state:**

   | State | Disposition |
   |---|---|
   | partial | Keep what is verified on disk; list the unfinished remainder as its own follow-up item |
   | failed | Retry once with a narrowed scope and the failure reason in the brief; if it fails again, do it sequentially yourself or report it as undone |
   | conflicted | Do not merge either side blindly; read both changes, pick the correct one or reconcile by hand, and record the choice in the conflict table |
   | blocked | Supply the missing input or re-split the work, then re-dispatch once; never force the same worker to retry unchanged |
   | no-return | If nothing verifiable exists on disk, mark it undone and re-dispatch once or do it sequentially |

3. **Enforce the retry budget.** One narrowed retry per worker. After a
   second failure the worker's scope goes to a different worker
   (reroute) or to sequential work by the orchestrator — never a third
   retry of the same brief. Record each retry in `ledger.md` with the
   reason.
4. **Apply the circuit breaker.** A worker that fails 3 times across the
   run is parked for the rest of the run: its remaining scope is
   rerouted to a backup worker or reported as undone. A parked worker
   is never re-dispatched in the same run.
5. **Re-run the merge gate** (phase 4) on anything recovered work
   changed. A fix that skips re-verification is unverified work.
6. **Close the ledger.** Every worker ends with one final line:
   `Worker <name>: <final state> (<deliverable path or undone reason>)`.
   Write the final report: what was built, what was verified and how,
   and what is still undone — in the user's language (Bengali for
   study/exam work).

## Return contract

Return to the orchestrator:

- `per_worker:` one line per recovered worker — original state,
  disposition, final state.
- `retries_used:` count, per worker.
- `rerouted:` workers whose scope moved, with the new owner.
- `undone:` every item still undone, with the reason and the follow-up.
- `ledger_path:` the path of `ledger.md`.

## Rules

- Never retry a failed worker endlessly. One narrowed retry, then
  reroute or an honest undone report.
- Never discard a run because one worker failed. The workers that
  succeeded stay done; only the failed worker is retried or escalated.
- Never present a partial run as complete. Undone workers are listed as
  undone.
- Never fix a worker's findings yourself in your own session when a
  review or re-dispatch is the path — hand-merged work skips
  verification.
- A worker that fails 3 times is parked for the run. No exceptions.
