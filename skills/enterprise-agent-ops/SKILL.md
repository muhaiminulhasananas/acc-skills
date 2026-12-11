---
name: enterprise-agent-ops
description: Operate long-lived or cloud-hosted agent systems in production — runtime lifecycle (start, pause, stop, restart), observability (logs, metrics, traces), least-privilege scopes and kill switches, staged rollout and rollback with audit logs and success/cost metrics. Use when running agent fleets on PM2, systemd, or containers that need monitoring, incident response, or deployment gates. Not for one-off CLI sessions.
---

# Enterprise Agent Operations

A demo agent needs a prompt. A production agent needs an operator's toolkit:
a way to stop it, a way to see what it did, a way to ship a change without
betting the fleet, and numbers that say whether it is earning its keep.

## The four control planes

1. **Lifecycle** — start, pause (drain current work, take no new), stop,
   restart, each as a deliberate command with a known state afterwards.
   "Kill the process and hope" is not a lifecycle.
2. **Observability** — structured logs, metrics, and per-task traces that
   link prompt, tool calls, cost, and outcome. If you cannot reconstruct one
   bad run, you cannot fix it.
3. **Safety** — least-privilege credentials per agent/route, scoped tool
   access, hard timeouts, retry budgets, spend caps, and a kill switch that
   works even when the agent is mid-loop.
4. **Change management** — immutable deployment artifacts, staged rollout,
   one-command rollback, and an audit log of who shipped what, when.

## Baseline before first production traffic

- Secrets injected from the environment/secret store, never baked into
  artifacts or prompts.
- Every high-risk action (external send, payment, deletion, permission
  change) writes an audit record before or as it executes.
- Budgets enforced in code: max steps, max wall-clock, max spend per task
  and per day. A prompt saying "be economical" is not a budget.
- Health signal that means something: task success on a canary set, not
  merely "process is up".

## Metrics that matter

Track per route/agent, not just globally: success rate, mean retries per
task, cost per *successful* task (cost per attempt hides failure spend),
time to recovery after an incident, and failure-class distribution
(tool error, timeout, refusal, bad output, budget exhausted). Alert on
changes in these, not on raw volume.

## Rollout discipline

Ship to a small slice first (one instance, one tenant, or shadow mode where
the new version runs but its actions are not executed). Compare success and
cost against the current version on comparable traffic. Promote in steps;
keep the previous artifact deployable until the new one has survived a
representative period. Rollback is a rehearsed command, not an improvisation
— test it before you need it.

## Incident pattern

When failure spikes: (1) freeze new rollouts, (2) capture representative
traces before they rotate away, (3) isolate the failing route — disable or
degrade that route rather than the whole fleet, (4) patch with the smallest
safe change, (5) run regression plus security checks, (6) resume gradually
while watching the metric that spiked. Write the timeline down while it is
fresh; memory edits incidents.

## Platform notes

- **systemd**: use units with restart policy, resource limits, and journal
  capture; `systemctl` state is your lifecycle truth.
- **PM2**: cluster mode and log rotation configured explicitly; saved process
  list versioned with the release.
- **Containers/orchestrators**: readiness vs liveness probes distinguished —
  a busy agent is not a dead agent; killing it mid-task creates the failure
  you were avoiding.

## Pitfalls

- Retries without budgets turning a provider outage into a spend incident.
- One shared credential for the whole fleet, so one leak compromises all.
- Dashboards of token volume with no success denominator.
- Rollout with no shadow/canary because "the change is small".

## Verification gate

Before calling a system production-ready, demonstrate: pause and kill switch
work under load, one past run can be fully reconstructed from traces,
rollback has been executed at least once in staging, and cost-per-success
is visible per route. Anything untested is assumed broken.
