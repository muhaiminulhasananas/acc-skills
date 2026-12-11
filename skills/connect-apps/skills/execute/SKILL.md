---
name: execute
description: "Use after connect proves the connection, for the approved actions only: run each action one at a time after its own approval, read every result back, and stop at the first failure."
---

# Execute (Connect Apps, Phase 4)

Your job: run the planned actions, each after its own approval, and bring
back proof for each one. You run nothing that was not planned and approved.

## What you receive

The plan return (actions, approval lines, budgets) and the connect return
(connection proven, authorised account/workspace).

## Steps

### 1. Take approvals in order, one action at a time

- Present the next action's approval line exactly as the plan wrote it:
  action + destination, in the user's words where possible.
- Wait for the user's explicit approval for THAT action. A draft shown to him
  is not approval. Approval for one action is not approval for the next.
- Destructive actions need their separate explicit approval naming the
  item being destroyed. Without it, skip the action and mark it DECLINED.
- If the user declines, mark the action DECLINED, move to the next action, and
  do not re-ask in the same run.

### 2. Run the action, then read the result back

- Run exactly the planned action with exactly the planned destination and
  content. No improvisation, no extra recipients, no extra fields.
- Immediately read the result back from the app: the returned ID, link, or
  timestamp the app reports. Record it verbatim.
- An action with no returned evidence is UNVERIFIED, not done — report it
  that way and do not claim success.

### 3. Handle failure by the budget, then stop

- Transient errors only (rate limit, timeout): retry at most twice, spaced
  out. A third failure ends that action as FAILED.
- Permission, auth, or "not authorised" errors: stop the run immediately.
  No retry, no workaround, no trying a different account.
- Any failure stops later actions that depend on the failed one. Independent
  later actions may continue only with their own approvals.
- Never send the same action twice because the first result was unclear —
  check in the app first whether it already landed, then decide.

## Return contract

Return exactly this, nothing else:

- **results[]:** each action with `action`, `destination`, `approval`
  (given / declined), `status` (done / unverified / failed / declined),
  `evidence` (returned ID, link, or timestamp verbatim, or "none"), and
  the date.
- **actions_run:** count of actions actually executed.
- **actions_declined:** count, with their names.
- **stopped_early:** yes / no, with the reason if yes.
- **retries_used:** per action, out of the budget of 2.

## Rules

- No approval, no action. No exceptions.
- No action outside the plan. An "obvious next step" that was not planned
  and approved does not run.
- Never claim success without evidence from the app. "It should have sent"
  is not a result.
- Never repeat an outward action to "make sure" — check first, then decide.
- No key, token, or password appears anywhere in the return.
