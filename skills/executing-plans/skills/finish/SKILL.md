---
name: finish
description: "Use after the final review is clean: report every ruling and deferred minor to the user, clean up this plan's workspace, and finish the branch. Nothing is deleted before the report is written."
---

# Finish (Executing Plans, Phase 5)

Your job: close the run honestly and leave nothing behind that the
user will need to reconstruct. The final message is the only place the
decisions you took on the user's behalf — and the findings you chose
not to act on — reach them.

## What you receive

The workspace (ledger, step map, test logs), the plan file, and the
Review phase's return (clean or not clean).

## Steps

### 1. Collect the report — before you delete anything

From the ledger, collect EVERY line containing `Ruling:` (setup,
task, and final rulings) in the order they were made, each with what
it costs if wrong. Collect EVERY `minor (deferred)` line.

Your final message carries both lists, exhaustive:

- **"Rulings I made"** — every ruling, in order, with its cost-if-wrong.
  If there are none, say so explicitly ("No rulings — the plan was
  executed as written").
- **"Deferred minors"** — every deferred minor, each as one line.
  If there are none, say so.
- **What was verified** — task count, step count, the final
  verification run and its result.
- **What is still open** — anything the Review phase left open, any
  stop condition that fired and how it was resolved, any step that was
  skipped with a ruling.
- If the final review was a self-review (no subagent tool), say so
  plainly: a self-review by the author is weaker than a fresh reviewer,
  and the user decides whether that is enough before merge.

Do not summarise the rulings into a shorter list. Do not drop the
cost-if-wrong from any ruling. The user agreed to inline execution on
the understanding that these decisions would reach them here.

### 2. Verify the finish conditions

All of the following must be true before cleanup:

- Every task has a `Task <N>: complete` line in the ledger.
- Every step in the step map is `verified` (or `ruled` / `skipped`
  with a ruling — never `pending`, `failed`, or `in_progress`).
- The final review is clean: all Critical/Important findings fixed
  (with RED→GREEN ledger lines) or ruled, suite green.
- The report in step 1 is written (in the final message, or in a
  handoff file if this phase runs as a subagent).

If any condition fails, do NOT clean up. Report what is open and stop.

### 3. Clean up this plan's workspace

- When the final review is clean and its fixes are committed, delete
  this plan's workspace directory —
  `~/workspace/executions/<plan-slug>/`. The git history (for code) or
  the deliverables themselves (for non-code plans) are the record now.
- Sibling directories belong to other plans; leave them alone.
- Never delete the workspace before the report is written. If the
  report is lost, the rulings are lost with it.

### 4. Finish the branch (code plans)

- Use the finishing flow in `~/.claude/skills/superpowers/skills/finishing-work/SKILL.md`
  (the original calls it superpowers:finishing-a-development-branch): the
  branch is merged/pushed only with the user's explicit approval for
  that side effect — approval for the plan is not approval for a push
  to a shared branch.
- For non-code plans, "finish" means the deliverable is in the user's
  hands (file delivered, form submitted only with explicit approval,
  document shared only with explicit approval).

### 5. Return

- Confirmation that the workspace is deleted (or why it is kept).
- The final message, with the exhaustive rulings and deferred-minors
  lists, ready for the user.

## Rules that never bend

- Never delete anything before the report is written.
- Never delete another plan's workspace.
- Never merge, push to a shared branch, publish, or submit anything
  without the user's explicit approval for that action.
- The rulings list is exhaustive. A ruling left out of the final
  message is a decision made in secret.
