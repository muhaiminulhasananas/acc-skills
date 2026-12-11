---
name: requesting-receiving-code-review-act
description: Phase 4 of requesting-receiving-code-review — fix verified feedback one item at a time in blocking, simple, complex order, test each fix, and record evidence per item; push back where the reviewer is wrong.
---

# Act (Requesting & Receiving Code Review, Phase 4)

Fix what held up, one item at a time, with proof each time. Then handle the push-backs honestly.

## Inputs

- The `to_fix` list and the `push_back` list from phase 3.
- The codebase at the reviewed range.

## Steps

1. **Fix in this order, one item at a time:**
   1. Blocking issues (breaks, security, data loss) — first.
   2. Simple fixes (typos, imports, naming) — next.
   3. Complex fixes (refactoring, logic changes) — last.
   Finish one (fix + evidence) before starting the next. Never skip a hard item to do the simpler ones first.
2. **Evidence per item, or it did not happen.** Every fixed item returns: item number, file + lines changed, what changed and why, and how it was verified (read-back, build/lint/test run — name the exact command and its result). An item with no evidence is reported as NOT fixed.
3. **Test each fix individually, then check for regressions.** Run the relevant tests after each fix, not only at the end. A fix that breaks an existing test stops the run on that item — record it, do not paper over it.
4. **Stop conditions — never guess, never silently skip:**
   - **Fix fails twice:** after 2 failed attempts on one item, stop on it, record `blocked — fix failed`, report the error, and continue with the next item. Never retry endlessly.
   - **Fix reveals the feedback was wrong:** stop on that item, move it to `push-back` with the evidence the attempt produced, and tell the user. Do not force the fix through.
   - **Fix grows scope:** if fixing one item requires a new feature or a refactor beyond the item, stop, record `blocked — scope grew`, and ask the user. Do not expand the change quietly.
5. **Push-backs.** For each `push-back` item, write the technical reasoning in one short paragraph citing the code or test that proves it (file:line, test name, or grep result). If the push-back is architectural or conflicts with a prior decision the user made, flag it for the user to decide — do not post it to a human reviewer without his yes.
6. **Hand-off to gh-address-comments when the feedback lives on a PR.** If the feedback arrived as PR comment threads and the user wants the threads themselves worked (replies posted, threads resolved), do not duplicate that machinery here: this phase fixes the code and records the evidence per thread, then hands the reply/resolve step to `gh-address-comments` (its reply phase) with the evidence attached. Say so in the return — never claim a thread was resolved when only the code was fixed.

## Rules

- **No batch fixes without testing.** One item, one test run, then the next.
- **Actions over words.** State the fix ("Fixed. [what changed, where]"), not praise of the feedback. In drafts for human reviewers, keep replies plain and technical; the user may add his own thanks — the agent does not perform gratitude on his behalf.
- **Do not re-run the review to chase a clean report.** One review round is a list of leads, not a loop — beyond the single re-request round in phase 5, fix the verified items, then stop; each fix adds new code that a fresh review would nitpick forever.
- **Never push or post in this phase.** Pushing the branch and posting replies belong to phase 5, after the user's approval.

## Return

Return to the coordinator, per item:

- `fixed:` item number, file + lines changed, what changed, verification command + result.
- `blocked:` item number, reason (`fix failed` / `scope grew`), error or evidence.
- `pushed_back:` item number, technical reasoning, proving code/test citation.
- `not_addressed:` every item from `to_fix` that was not fixed, with the exact reason — the list must account for 100% of the phase-3 `to_fix` list.
- `handoff:` if PR threads are involved, the evidence bundle for `gh-address-comments`.
