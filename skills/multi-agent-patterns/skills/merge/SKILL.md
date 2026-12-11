---
name: multi-agent-patterns-merge
description: Phase 4 of multi-agent-patterns — merge worker deliverables per the pattern's merge rule, build a conflict table, run the verification gate, and report what is done and what is still undone.
---

# Merge (Multi-Agent Patterns, Phase 4)

Combine the workers' files into one result. Merge from the files workers
wrote, never from paraphrases of their return messages — that is the Muse
answer to the telephone game.

## Inputs

- `plan.md` (merge rule), `ledger.md`, worker deliverables on disk,
  worker return files in `returns/`.

## Steps

1. **Collect.** For every worker, check its return against its brief:
   deliverable present on disk, inside its owned files, matching the
   definition of done. A deliverable that is missing or outside its
   owned files is not collected — it is flagged for phase 5.
2. **Apply the pattern's merge rule** (from `plan.md`):
   - **Fan-out / fan-in:** union the branches, dedupe identical
     findings, keep the stronger evidence where two branches overlap.
   - **Pipeline:** the merged result is the last stage's output; every
     earlier stage's gate must have passed, or the merge stops.
   - **Supervisor:** read worker files verbatim and synthesise without
     rewording evidence. A claim in the synthesis names the worker file
     it came from.
   - **Debate:** the verdict stands, the losing side's strongest point
     is recorded as dissent, and neither side's evidence is deleted.
   - **Hierarchical:** each layer's sign-off is checked in order; a
     layer without sign-off blocks the layers below it.
   - **Shared blackboard:** read the blackboard files in ownership
     order; a file written by two workers is a conflict, not a merge.
3. **Build the conflict table.** Every disagreement between workers gets
   one row: the claim, the workers on each side, the evidence each side
   cites, and the ruling (which side won and why, or "unresolved —
   reported as open"). A merge with no conflict table is incomplete when
   any two workers disagree.
4. **Run the verification gate.** The gate from `plan.md` checks the
   merged result as a whole, not each branch in isolation: the full
   document read-through, the full test run, or the full checklist —
   whichever the task's definition of done names. Spot-check at least
   one deliverable per worker yourself; workers can make the same
   systematic error in parallel.
5. **Report per worker:** state, what changed, what was verified, and
   what is still undone. Write the merged result to its deliverable
   path and record it in `ledger.md`.

## Return contract

Return to the orchestrator:

- `merged_path:` the path of the merged deliverable.
- `per_worker:` one line per worker — state, what was merged, what was
  verified.
- `conflicts:` the conflict table, or `none`.
- `gate:` passed or failed, with what the gate checked.
- `undone:` every worker or item still undone, with the reason.

## Rules

- Never merge from a return message. Merge from files on disk.
- Never resolve a conflict by picking a side silently. The ruling and
  its reason go in the conflict table.
- Never report the run as complete while any worker is partial, failed,
  conflicted, or unverified. Undone items are listed as undone.
- Never reword worker evidence in a supervisor synthesis. Quote or cite
  the worker file.
- A gate failure sends the run to phase 5, not to a silent re-merge.
