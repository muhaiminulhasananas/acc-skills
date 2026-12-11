---
name: linear-scope
description: "Linear phase 2 — clarify the user's goal and resolve the exact team, project, issue and cycle identifiers before any tool call edits anything. Use after connection, before execution."
---

# Linear — Phase 2: Scope

Turn a loose request ("triage the bugs", "plan the sprint", "what is
blocked?") into a resolved target: one goal, one team, one project or cycle,
and the exact identifiers the writes will touch.

## Method

1. **Clarify the goal and scope.** One of: issue triage, sprint/cycle
   planning, documentation audit, workload balance, release planning,
   dependency check, status update, labeling, retrospective — or a single
   issue read / create / update. Ask at most two short questions, only when
   the answer changes which team, project or cycle is touched. Never ask
   the user which skill or tool to use.
2. **Memory first.** Run `muse.memory_search` for the team/project names
   the user already uses (ShopExample, ExampleApp, his team keys). His own
   records outrank a web guess — but a memory hit is still a hypothesis
   until Linear confirms the team exists.
3. **Resolve identifiers, in this order, by reading — never by guessing:**
   - Team: list teams, match by name. A name that matches two teams is
     ambiguous — stop and ask, do not pick one.
   - Project: list projects for that team, match by name.
   - Issue: search / list by key (e.g. `FAS-123`) or by title + labels;
     confirm the exact issue ID before editing.
   - Cycle: list cycles for the team; confirm the cycle name/number and its
     dates before assigning anything to it.
   - Labels / statuses / users: list the team's labels, statuses and users
     before using one in a write. A label that does not exist is not created
     silently — propose it and wait for approval.
4. **Confirm the change set.** Before execution, state: goal, team, project
   or cycle, the identifiers resolved, and — for writes — each field change
   as old value → new value. This is the approval checkpoint; execution does
   not start without it.
5. **Stop conditions.** Stop and report instead of guessing when: the team
   name matches nothing in Linear, the issue key does not exist, the cycle
   is closed, or the user named a person who is not on the team.

## Budgets

- At most 3 list calls to locate the target. If the target is still not
  found, stop and report what was searched — do not widen the search
  endlessly.
- At most 1 get call per issue in this phase (full reading belongs to
  Execute).

## Return schema

Return exactly this:

```json
{
  "goal": "bug triage",
  "team": {"name": "ShopExample", "id": "<id>", "key": "FAS"},
  "project": {"name": "...", "id": "<id>"},
  "cycle": {"name": "...", "id": "<id>"},
  "issues": [{"key": "FAS-123", "id": "<id>", "title": "..."}],
  "labels": ["bug"],
  "statuses": ["In Progress"],
  "assignees": ["..."],
  "change_set": [{"issue": "FAS-123", "field": "status", "from": "Todo", "to": "In Progress"}],
  "ambiguous": [],
  "not_found": []
}
```

- Omit `project` / `cycle` / `change_set` when the task has none.
- `ambiguous` and `not_found` list anything unresolved, with what was
  searched — execution must not proceed on those items.
