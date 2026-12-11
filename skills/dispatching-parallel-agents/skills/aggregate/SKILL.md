---
name: aggregate
description: "Phase 3 of dispatching-parallel-agents — collect every branch return from the dispatch ledger, check for conflicts, verify the merged result on disk, handle each failed or partial branch once, and report per branch what is done, verified, and still undone. Use after all branches in a wave have returned."
---

# Aggregate (Dispatching Parallel Agents, Phase 3)

Your job: turn a pile of branch returns into one verified result — or an honest report of what is still undone. You do no new branch work. You collect, check, verify, and report.

## What you receive

The dispatch ledger: every branch, its brief, its return or no-return state, and any mid-flight notes. Plus the original task and the decompose plan.

## Steps

### 1. Collect every return against its brief

- For each branch, match its return to its brief: deliverable present, on disk, inside its owned files, matching its definition of done.
- A return that claims work but names no verifiable file or result is treated as unverified, not done.
- Record each branch's state in exactly one of: **done**, **partial**, **failed**, **conflicted**, **no-return**. A branch with no return is no-return — never assume it finished.

### 2. Check for conflicts

- **File conflicts:** did any two branches write the same file, or did a branch write outside its owned files? List every overlap with file paths.
- **Content conflicts:** do any two returns contradict each other (different facts, different decisions, duplicated work)? List each contradiction with both sides quoted.
- **Duplicate work:** did two branches do the same thing? Keep one, discard the other, and say which.
- Resolve conflicts before merging: read both changes, pick the correct one or reconcile them by hand, and record the choice and why. Never merge both sides blindly and never silently drop one side.

### 3. Verify the merged result

- Run the check that proves the whole thing works together — not each branch on its own. Examples: the full test suite after parallel bug fixes; a full read-through of the merged document; the validator on every skill built in a batch; the build of the whole app.
- **Spot-check:** read at least one deliverable per branch yourself, on disk. Branch agents can make the same systematic error in parallel — the spot-check is what catches it.
- A branch passes only when its deliverable is verified on disk. A report alone is never verification.

### 4. Handle each failed branch — once, per branch

| Branch state | Disposition |
|---|---|
| done | Merge after verification. |
| partial | Keep what is verified. List the unfinished remainder as its own follow-up item with its scope and owner — never present partial work as done. |
| failed | Retry once with a narrowed scope and the failure reason in the new brief. If it fails again, mark it undone and hand it to the orchestrator for sequential work — never retry endlessly. |
| conflicted | Resolve by hand (step 2), record the choice, then re-verify the merged result. |
| no-return | Check the files on disk. If nothing verifiable exists, mark it undone and recommend re-dispatch or sequential work. |

- A failed branch never discards the run. Branches that succeeded stay done; only the failed branch is retried or escalated.
- A retry is a new dispatch of one branch, with the failure reason in its brief — not a repeat of the same brief that already failed.

### 5. Decide the wave outcome

- **Wave complete:** every branch done and verified, merged result verified. Report it as complete.
- **Wave partial:** at least one branch partial, failed, conflicted, or no-return after its one retry. Report exactly which branches are undone and why, and what the next step is for each (retry, sequential work, or user decision).
- **Next wave:** if the decompose plan has more waves, say so and hand the remaining branches back to the orchestrator for the next dispatch — after this wave is fully reported, not before.

### 6. Report — per branch, no exceptions

Never report the run as complete while any branch is partial, failed, conflicted, unverified, or no-return. The report names the undone work plainly.

## Return contract

Return exactly this, nothing else:

- **task:** verbatim or lightly normalised.
- **per_branch[]:** each with `label`, `state`, `deliverable` (path or "none"), `verified` (yes/no + what check ran), `changes` (one line per change), `undone` (what remains, or "none").
- **conflicts[]:** each with the file or claim, both sides quoted, and the resolution chosen with its reason (or "none").
- **merged_verification:** the whole-result check that ran, its outcome, and the spot-checks done (one per branch).
- **retries[]:** each retried branch, the narrowed scope, and its new state (or "none").
- **wave_outcome:** complete / partial / next-wave-pending, with the next step for every undone branch.
- **what_was_not_checked:** anything the merge did not verify.

## Rules

- Never claim a branch's work is done from its report alone. Verify the deliverable on disk.
- Never merge conflicting changes blindly. Read both sides, choose, record why.
- Never retry a failed branch more than once. One narrowed retry, then sequential work or an honest undone report.
- Never present a partial wave as complete. Undone branches are listed as undone.
- Never discard a successful branch because another branch failed. The run's good work stays good.
- Never take an outward action (email, message, post, send, purchase, deploy) from this phase. Approval stays with the orchestrator.
- No passwords, tokens, or secrets in any return or report, ever.
