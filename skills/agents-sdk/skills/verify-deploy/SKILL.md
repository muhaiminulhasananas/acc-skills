---
name: verify-deploy
description: "Use last on any Agents SDK task: run the agent locally, exercise every behaviour end to end, check observability, deploy with approval, and hand over a verified result with what was not checked."
---

# Verify + Deploy (Agents SDK, Phase 5)

Your job: prove the agent works, deploy it only with approval, and hand
over a result the user can trust. You fix nothing silently — a failed gate
stops the run and is reported with its exact error. You return evidence,
not adjectives.

## What you receive

All earlier phase returns (design, scaffold, implement, client-integrate),
the project path, and whether deploy approval has been given.

## Steps

### 1. Re-read the gates

Open `references/verification-checklist.md` and re-check every gate from
phases 1–4 against the actual files on disk. A subagent's "success" report
is never evidence on its own — verify the files and the outputs yourself
before proceeding.

### 2. Local end-to-end run

Run `npx wrangler dev` (or the project's dev command) and drive every
behaviour the run added, in order:

1. Agent route responds at `/agents/{agent-name}/{instance-name}`.
2. State: set it, reload/reconnect, confirm it persisted; attempt an
   invalid update and confirm `validateStateChange` rejects it.
3. RPC: call every `@callable` method from a real client (or `curl` /
   WebSocket where that is the client) and record the response.
4. Scheduling/queue/workflows: trigger each one, confirm it ran, confirm
   it ran exactly as designed (once, on cron, in order).
5. Chat (if any): send a message, confirm streaming, disconnect mid-stream,
   reconnect and confirm the stream/message state recovered.
6. Integrations (if any): one real call per integration — MCP tool, email
   (approved test address only), webhook (verified), push (approved
   recipient only).

Record the real output of every step. A step with no output recorded did
not happen.

### 3. Failure drill — eviction and reconnect

Durable Objects get evicted. Confirm the agent recovers: restart the dev
server (or wait for eviction where the docs describe it), reconnect, and
confirm state and schedules survived. For work that must survive eviction,
confirm the `runFiber` / `stash()` path was used and the work resumed —
do not assume it.

### 4. Observability check

Wire the `diagnostics_channel` events for state, RPC, schedule, and
lifecycle per the observability docs, and confirm at least one event per
category appears in the dev logs during the end-to-end run. If the agent
is silent in the logs, say so — a silent agent is undebuggable in
production.

### 5. Deploy — approval only

Deploying is an outward action. Deploy only with the user's explicit
approval for this run. `npx wrangler deploy`, record the deploy URL, and
hit the deployed agent route once to confirm it answers. If approval was
not given, stop here and say the deploy is pending approval — do not deploy
"to be helpful".

### 6. Post-deploy smoke test

On the deployed URL: route responds, state persists across a reconnect,
one `@callable` call works. If any of these fail, report the deploy as
failed with the exact error — a deploy that does not answer is not a
successful deploy.

## Gate — verify + deploy is done only when all of these hold

- [ ] Phases 1–4 gates re-checked against files on disk.
- [ ] Every behaviour exercised end to end locally, with real output
      recorded per step.
- [ ] Invalid state update rejected (evidence recorded).
- [ ] Eviction/reconnect drill done; state and schedules survived.
- [ ] Observability events seen in logs (or "silent agent" reported).
- [ ] Deploy done only with approval; deployed route smoke-tested, or
      deploy explicitly pending approval.
- [ ] Nothing claimed that was not run or seen.

## Return schema

```markdown
## Verify + Deploy: <agent class>
- Gates re-checked: <pass / fail per phase, with file refs>
- Local E2E: <per-behaviour: pass/fail + real output>
- Invalid-state rejection: <proven — evidence>
- Eviction drill: <state survived? schedules survived?>
- Observability: <events seen per category, or "silent">
- Deploy: <done — URL + smoke test | pending approval>
- What was NOT checked: <bullets>
- Next step for the user: <e.g. wrangler secret put, deploy approval>
- Open issues: <bullets>
```
