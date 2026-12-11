---
name: automation-audit-ops
description: Audit what automations actually exist and work — cron jobs, CI workflows, hooks, connectors, MCP servers, wrappers, webhooks — classifying each as configured, authenticated, verified, stale/broken, or missing, then recommending keep/merge/cut/fix-next. Use when asked what's live, what's broken, where overlap exists, or before fixing/rebuilding automation.
---

# Automation Audit Ops

Automation accumulates. Jobs get created in three systems, hooks outlive
the workflows they served, connectors stay "connected" long after their
auth died, and two tools quietly do the same job. Before fixing or
rebuilding anything, get an evidence-backed inventory: what exists, what
actually runs, and what deserves to survive.

This is an audit-first skill: read-only until the evidence table exists
and the user chooses what to change.

## Guardrails

- **Start read-only.** Inventory and recommendations first; fixes only on
  explicit request.
- **Configured ≠ working.** A config entry, a skill mentioning a tool, or
  a job definition proves intent, not life. Every claim needs a proof path.
- **Separate the states** (below) instead of collapsing everything into
  "exists".
- **Don't merge or delete** overlapping surfaces before the evidence table
  shows what each one actually does and who depends on it.

## Step 1: Inventory the Real Surface

Read the live systems, not memory or docs about them:

- Scheduled jobs: cron, OS timers, platform schedulers, CI schedules.
- CI/automation workflows: definitions *and* recent run history.
- Hooks: repo hooks, agent hooks, webhook receivers, wrapper scripts.
- Connectors/integrations: MCP servers, app connections, API integrations
  and their auth state.
- Entry points people actually invoke: commands, aliases, dashboards.

Group by surface so overlap becomes visible: local runtime · repo CI ·
connected external systems · messaging/notifications · billing/customer
ops · research/monitoring. Pull in adjacent skills when the audit needs
them (workspace/connector inventory, CI history, cost/billing analysis,
platform-docs research) — but the inventory discipline stays the same.

## Step 2: Classify Every Item Twice

**Live state** — exactly one per item:

| State | Meaning | Proof |
|---|---|---|
| Verified | Ran successfully recently | run log / timestamp / output |
| Configured | Defined, but no recent successful run found | config entry |
| Authenticated | Connected with valid credentials (may still be unused) | auth check |
| Stale/broken | Failing, auth-expired, or pointing at dead targets | error signature |
| Missing | Expected/needed capability with no implementation | gap vs requirements |

**Problem type** (if any): active breakage · auth outage · stale status
(someone believes it works; it doesn't) · overlap/redundancy · missing
capability. Stale status is the most dangerous — it suppresses fixes.

## Step 3: Trace the Proof Path

Every important claim cites its source: file path, workflow run ID, hook
log, config entry, recent command output, exact failure signature. Where
state is genuinely ambiguous (no logs retained, no access), say "couldn't
verify" rather than rounding up to "probably fine". An audit that hides
its uncertainty is worse than no audit.

Pay attention to fan-out and cost: one event triggering five webhooks,
queued jobs billing while idle, duplicate notifications. Overlap isn't
only untidy — it costs money and creates conflicting actions.

## Step 4: Decide — Keep / Merge / Cut / Fix Next

One call per overlapping or suspect surface:

- **Keep** — verified, used, canonical lane for its job.
- **Merge** — two surfaces do one job; name the survivor and what migrates.
- **Cut** — dead, duplicated, or cost without value; note anything that
  must be preserved first (logs, data, dependents).
- **Fix next** — broken but valuable; name the exact failure and first step.

Sequence by value: fix the broken high-signal path before tidying
low-value redundancy. The goal is one canonical lane per job, not
preserving every historical path.

## Report Shape

```
CURRENT SURFACE
- <automation> · <surface> · <live state> · proof: <source>

FINDINGS
- breakage / overlap / stale status / missing capability, with evidence

RECOMMENDATIONS
- keep / merge / cut / fix-next, one line each with reason

NEXT MOVE
- the single highest-value action, and what it unblocks
```

## Verification Gate

The audit is complete when: every surfaced automation has a live-state
label with proof; overlaps are named with a survivor recommendation;
broken-but-believed-working items are called out explicitly; and
unverifiable items are listed as such. No fixes were made during the
audit unless the user asked for them.

## Pitfalls

- Answering from memory when the live inventory can be read.
- Treating "present in config" as "working".
- Fixing cosmetic redundancy while the main pipeline is silently dead.
- Widening an inventory request into an unrequested rebuild.
- Deleting the "duplicate" that turns out to be the only one with
  working auth.
