---
name: linear-report
description: "Linear phase 5 — verify what actually changed, summarize results, call out gaps and blockers, and propose next actions. Use last on every Linear task; never present a write as done without this verification."
---

# Linear — Phase 5: Report

Close the task with a verified summary. A write is not "done" because the
call returned — it is done because a re-read confirmed it, or because this
phase says plainly it could not be confirmed.

## Method

1. **Verify.** For every write Execute claims, re-read the issue / project /
   comment and confirm the field actually holds the new value. Record
   verified vs. unconfirmed per item. A write with no confirming re-read is
   reported as **unconfirmed**, never as done.
2. **Summarize results.** What changed (issue key, field, old → new), what
   was read and not changed, and what was skipped with the reason. Keep it
   short: one line per item, grouped by workflow step.
3. **Call out gaps and blockers.** Anything Scope marked `not_found` or
   `ambiguous`, any failure Execute reported, any item still awaiting
   approval, and any issue whose state could not be verified. Never hide a
   gap behind a confident summary.
4. **Propose next actions.** Additional issues, label changes, assignments
   or follow-up comments — as proposals, not as work already done. Name the
   approval each one still needs.
5. **Language.** The summary for the user can be in Bengali when the task is
   his own work (ShopExample, ExampleApp, study); issue keys, titles and
   field values are quoted exactly as Linear shows them, never translated.
6. **Never claim what was not run or seen.** Every status, assignee and due
   date in the report carries the time it was last read. If the data is from
   an earlier phase, say so.

## Return schema

Return exactly this, and hand it to the orchestrator as the task's final
answer:

```markdown
## Linear — <goal>

**Verified changes** (re-read confirmed)
- FAS-123: status Todo → In Progress (confirmed 12:31)

**Unconfirmed** (write sent, re-read not possible)
- (none, or the item + why)

**Skipped / awaiting approval**
- FAS-124: reassignment proposed, not approved

**Gaps & blockers**
- FAS-125: blocker issue not found in Linear

**Next actions (proposals, need approval)**
- Open a documentation issue for the outdated API auth doc

**Checked at:** <time, Asia/Dhaka> — Linear state as of this time only.
```

- If there are no verified changes, the section says "(none)" — never
  dress up a read-only task as a set of changes.
- If a write failed, it appears under **Gaps & blockers** with the exact
  error and the verified state after the failure.
