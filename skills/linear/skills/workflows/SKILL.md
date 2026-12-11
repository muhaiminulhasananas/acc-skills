---
name: linear-workflows
description: "Linear phase 4 — run one named practical workflow end to end: sprint planning, bug triage, documentation audit, workload balance, release planning, dependencies, status updates, smart labeling, or a retrospective. Use after scope, driving execution for that workflow."
---

# Linear — Phase 4: Workflows

One named workflow, run end to end on the identifiers Scope resolved. Each
workflow below is a checklist, not a suggestion — follow its steps in order
and report against them. If the user's request matches none of them, say so
and run it as a single-issue task through Execute instead of forcing a fit.

## Sprint Planning

1. List open issues for the target team; sort by priority, then by due date.
2. Present the top items with estimates and ask which belong in the cycle —
   do not auto-fill a sprint.
3. Create the new cycle (e.g. "Q1 Performance Sprint") only after approval,
   then assign the approved issues to it with assignees confirmed per issue.

## Bug Triage

1. List critical / high-priority bugs (label `bug`, priority urgent/high).
2. Rank by user impact, not by age — read each issue's description before
   ranking; a title alone is not evidence of impact.
3. Present the ranked top items with the proposed move (e.g. → "In
   Progress") and wait for approval before moving any of them.

## Documentation Audit

1. Search documentation for the named topic (e.g. API auth).
2. For each gap or outdated section, open one issue labelled
   `documentation` with the exact fix described — one gap, one issue.
3. Never open a documentation issue from a search snippet alone; the doc
   itself must have been read.

## Team Workload Balance

1. Group active issues by assignee; count open issues and urgent ones per
   person.
2. Flag anyone with a high load (more than ~8 active issues, or 3+ urgent)
   and propose a redistribution — suggest first, apply only after approval.
3. Never reassign silently, and never reassign away from someone without
   saying who it goes to.

## Release Planning

1. Create the project (e.g. "v2.0 Release") only after approval, with
   milestones as separate items: feature freeze, beta, docs, launch.
2. Generate the milestone issues with estimates, linked to the project.
3. Report the project ID and the milestone list; do not claim a release date
   Linear did not store.

## Cross-Project Dependencies

1. Find all issues in status `blocked` (or labelled `blocked`).
2. For each, identify the blocker issue; if the blocker has no issue, create
   one and link it — after approval, naming the link.
3. Report blocked issues whose blocker could not be found; do not invent a
   blocker to close the list.

## Automated Status Updates

1. Find the user's issues with stale updates (no comment in 7+ days).
2. Draft one status comment per issue from its current state and blockers —
   never from a guess about what "probably" happened.
3. Present the drafts; post only the approved ones.

## Smart Labeling

1. List unlabeled issues; read each one before suggesting a label.
2. Suggest labels from the team's existing label list; propose a genuinely
   missing label category and wait for approval before creating it.
3. Never create a label that duplicates an existing one under a different
   name — check first.

## Sprint Retrospectives

1. Read the last completed cycle: completed vs. pushed work, by issue.
2. Write the report from the cycle data only — counts, keys, titles.
3. Open discussion issues for patterns found (e.g. repeated carry-over),
   one per pattern, after approval.

## the user-specific workflows

- **ShopExample sprint:** a Sprint Planning run whose team is ShopExample; the
  cycle name and dates come from the user, and issues are the ShopExample roadmap
  items (fashion → medicine → gadget accessories, then grocery). Summaries
  for the user can be in Bengali; issue titles stay as the team wrote them.
- **ExampleApp release:** a Release Planning run for the Android app;
  milestones include build, phone test, and partner-mail test. Do not mark
  a milestone done unless the test was actually run and reported.

## Return schema

Return exactly this:

```json
{
  "workflow": "bug triage",
  "steps_completed": ["listed 14 critical/high bugs", "ranked top 5 by impact"],
  "decisions_made": [{"issue": "FAS-123", "decision": "moved to In Progress"}],
  "awaiting_approval": [{"issue": "FAS-124", "proposed": "reassign to …"}],
  "unresolved": [{"issue": "FAS-125", "reason": "blocker issue not found"}]
}
```

- `steps_completed` quotes what was actually done, in order.
- Anything not approved goes in `awaiting_approval`, never silently done.
