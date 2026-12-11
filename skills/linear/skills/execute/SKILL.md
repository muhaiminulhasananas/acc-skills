---
name: linear-execute
description: "Linear phase 3 — run the resolved plan: read first in logical batches, then apply only the approved writes, with bulk rules and no automatic retries. Use after scope, before reporting."
---

# Linear — Phase 3: Execute

Run the plan Scope resolved. Read first, write second, in logical batches —
and never write anything Scope did not put in the approved change set.

## Method

1. **Read the live tool schemas first.** Run
   `/opt/hatch/bin/linear list-tools` and read the live input schema for
   every tool this phase will call. Never guess a tool name or a required
   field. The GitHub original's Codex MCP names (`list_issues`, `get_issue`,
   `create_issue`, …) are **not** Muse tool names — do not use them.
   While the grant is read-only, write tools are hidden and `list-tools`
   returns `additional_access` entries for them instead; that means the
   write needs a scope escalation first (see Connect), not a different tool
   name.
2. **Read first (list / get / search) to build context.** Then create or
   update (issues, projects, labels, comments) with all required fields.
   For bulk operations, state the grouping logic before applying changes.
3. **Batches.** Related changes go in one batch; at most 10 writes per
   batch. Break larger work into smaller batches and say so before starting.
   Follow the returned pagination fields to read more — do not present the
   first page as the whole list.
4. **Keep fields outside the requested change untouched.** Resolve the team,
   project and issue before editing; never overwrite a field that was not in
   the approved change set, and never drop a relationship (parent, blocker,
   label) the issue already had.
5. **Approval is per change set, not per phase.** If execution uncovers a
   change Scope did not approve (a missing label, a different assignee, an
   extra issue), stop, present it, and wait — do not fold it silently into
   the batch.
6. **Never retry a failed or timed-out write automatically.** Read the issue
   first: Linear may already have applied the change. A duplicate comment
   or a duplicate issue is worse than a missed write. Report the failure
   with the exact error and what was verified.
7. **Deletion and archiving.** Never delete an issue, project or comment
   unless the user explicitly asked for that deletion, naming the item.
   Archiving is the safe default; say which one was used.

## Budgets (fixed — do not exceed silently)

- At most 3 list calls to locate a target; at most 1 get call per issue
  before editing; at most 10 writes per batch.
- If a batch would exceed the budget, stop, report what is done, and ask
  whether to continue. Never loop to finish silently.

## Return schema

Return exactly this:

```json
{
  "reads": [{"tool": "...", "target": "FAS-123", "result": "status Todo, assignee …"}],
  "writes_applied": [{"issue": "FAS-123", "field": "status", "from": "Todo", "to": "In Progress"}],
  "writes_skipped": [{"issue": "FAS-124", "reason": "not in approved change set"}],
  "failures": [{"issue": "FAS-125", "error": "<exact error>", "verified_state": "unchanged — read after failure"}],
  "pages_read": 1,
  "budget_used": {"lists": 2, "gets": 3, "writes": 3}
}
```

- `reads[].result` is a one-line summary of what the call actually
  returned, not a claim about what it "should" show.
- `failures[].verified_state` is mandatory: what a re-read showed after the
  failure. If no re-read was possible, say so — never claim the state.
