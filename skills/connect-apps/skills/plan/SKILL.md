---
name: plan
description: "Use after assess returns COMPOSIO with the key gate passed, before any setup: pick the app toolkit and exact actions, set minimal scopes, and write the approval plan and fallback."
---

# Plan (Connect Apps, Phase 2)

Your job: turn a COMPOSIO route decision into a tight, least-privilege plan.
You do no setup and no actions. You return a plan the connect phase executes
and the execute phase is held to.

## What you receive

The assess return (app, actions wanted, route COMPOSIO, key gate passed),
plus the user's request and today's date.

## Steps

### 1. Verify the app is actually supported

- Check Composio's public docs (`browser.search`, then `browser.open` on
  the toolkit page) for this app: is there a toolkit, and which actions does
  it offer?
- Match each wanted action to a real toolkit action by name. An action with
  no matching toolkit action is marked UNSUPPORTED — it leaves the plan, and
  the plan says what happens instead (native read, manual step, or dropped).
- If the app has no toolkit at all, return PLAN_FAILED with the doc links
  checked. Do not invent a toolkit or an action.

### 2. Set minimal scopes

- For each planned action, list the smallest permission it needs (read vs
  write, which objects: e.g. one channel, one board, one folder).
- Drop every action the user did not ask for, even if the toolkit offers it.
  "Connect everything the toolkit allows" is never in the plan.
- Note any scope that is broad or destructive (delete, admin, all-channel
  access) and flag it for a separate explicit approval in Phase 4.

### 3. Write the approval plan

- Every outward action gets its own approval line: action + destination,
  in the user's words where possible ("Post 'deploy complete' to Slack
  #general").
- Destructive actions get a separate approval line that names the item
  being destroyed.
- Read-only probes (the Phase 3 connection test) need no approval line.
- The plan states the order actions run in, and that execution stops at the
  first failure.

### 4. Name the risks and the fallback

- Risks, in one line each: account/terms-of-service risk of the planned
  actions, what happens if OAuth is revoked mid-run, what happens if the
  toolkit action behaves differently from its docs.
- Fallback per action: if Composio cannot do it, what is the manual step or
  the native alternative? An action with no fallback is marked as such.
- Budget: at most 2 setup attempts (Phase 3), at most 2 retries per action
  on transient errors only. State the stop conditions verbatim.

## Return contract

Return exactly this, nothing else:

- **app:** name verbatim.
- **toolkit:** Composio toolkit name and the doc URL it was verified against,
  with the date checked.
- **actions[]:** each with `action`, `toolkit_action`, `destination`,
  `scope`, `approval_line`, `destructive` (yes/no), `fallback`.
- **unsupported[]:** wanted actions with no toolkit match, and what happens
  instead (or "dropped").
- **approval_plan:** the ordered approval lines, in the order they will be
  asked.
- **risks[]:** one line each.
- **budgets:** setup attempts (2), retries per action (2, transient only),
  stop conditions.
- **out_of_scope:** anything not in this plan, so later phases don't add it.

## Rules

- Only actions the user asked for. Never add a "useful extra" action.
- Never claim a toolkit action exists without the doc URL and check date.
- A plan with zero supported actions is PLAN_FAILED, not an empty plan.
- Never include a key, token, or password anywhere in the plan.
