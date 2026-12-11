---
name: requesting-receiving-code-review-close
description: Phase 5 of requesting-receiving-code-review — draft replies for approval, re-request review only when the fix changed the shape of the work, and log the lesson so the same feedback does not recur.
---

# Close (Requesting & Receiving Code Review, Phase 5)

Close the loop: tell the reviewer what happened to every item, get a second look only when the work changed shape, and remember the lesson.

## Inputs

- The phase-4 return: `fixed`, `blocked`, `pushed_back`, `not_addressed`.
- The phase-3 `to_answer` questions and their answers.
- The reviewer's verdict from phase 2 and the effort tier.

## Steps

1. **Draft one reply per feedback item** (for a human reviewer or a PR thread; for a subagent reviewer, the "reply" is the close report itself):
   - Fixed: "Fixed in [file:lines]. [One line on what changed.]"
   - Answered: the answer, citing the code (file:line) it rests on.
   - Pushed back: the technical reasoning in one short paragraph, with the proving citation. No defensiveness, no apology.
   - Blocked / not addressed: the exact reason and what would unblock it.
   Keep every reply plain and technical. Show the user the exact reply text first.
2. **Approval before any outward action.** Posting a reply, resolving a thread, pushing a branch — each needs the user's explicit yes in this run. His approval of the fix list was not approval to post. Never post, resolve, or push without that yes.
3. **Re-request review only when the fix changed the shape of the work.** Re-run phases 1–2 (prepare the new range, request again) when a fix changed behaviour, structure, or a public interface. Do not re-request for typos, naming, or a one-line fix that was tested — the verification in phase 4 is the evidence. One re-request round maximum per review cycle; after that, the remaining items are decided by the user, not by another review loop.
4. **Verify the close.** Re-read the fixed files (read-back) and confirm the final report accounts for 100% of the triage list: every item is `fixed`, `answered`, `pushed-back`, `out-of-scope`, or `blocked — awaiting the user`. An item in triage and nowhere in this report is a failure of the run — say so and fix the report.
5. **Log the lesson.** Append one entry to the project's review log (or the run report, if the project has no log): the feedback that recurred or surprised, the decision behind the push-back, and the rule to remember next time (e.g. "streak resets after Fajr, not midnight — settled 2026-11-16"). The point is that the same feedback does not come back on the next change. If the lesson is a durable decision about the user's code, hand it to memory-curator instead of burying it in a log.

## Rules

- **No reply without approval.** Drafts are shown, never sent on the assumption that approval of the fix was approval to post.
- **No endless re-review.** One re-request round maximum; then the user decides.
- **State corrections factually.** If a push-back turned out wrong, the reply says so in one line ("Checked [X] — you were right, it does [Y]. Fixed now.") and moves on. No long apology, no defence of the push-back.
- **Never claim a thread resolved when only the code was fixed.** Resolution happens in the thread, after approval, and is reported with the link or the thread state — not assumed.

## Return

The final report to the user:

- **Verdict:** the reviewer's Assessment and whether it still stands after the fixes.
- **Per item:** number, reviewer, disposition (`fixed` / `answered` / `pushed-back` / `out-of-scope` / `blocked`), file + lines changed, verification evidence, reply posted (yes/no + text or link).
- **Not addressed:** every item not fixed, with the exact reason.
- **Re-review:** whether one was requested, and its verdict — or why not.
- **Lesson logged:** the one-line lesson and where it was recorded.
- **What was not checked:** anything the run could not verify.
