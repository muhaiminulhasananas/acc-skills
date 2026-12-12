---
name: autonomous-agent-harness
description: Set up an agent that operates on its own schedule — persistent memory, recurring jobs, a task queue, dispatched headless runs, and optionally computer/browser use — assembled from an agent runtime's native pieces plus an external scheduler. Use when the user wants continuous or scheduled autonomous operation ("run this daily", "keep monitoring X"), or a self-directing assistant that remembers across sessions.
---

# Autonomous Agent Harness

An autonomous harness is not a product you install; it's an assembly:
memory that persists, a scheduler that fires, a queue that holds work,
tools that act, and boundaries that keep all of it inside what the user
actually approved. This skill builds that assembly from parts a modern
agent runtime already provides, and is explicit about which parts it
doesn't.

## Consent and Scope Come First

Autonomy without explicit scope is how agents send email nobody asked for.
Before enabling anything, agree and record:

- **Capabilities:** scheduling, persistent memory writes, dispatched/remote
  runs, computer/browser control, external posting/messaging, modifying
  third-party resources, reading private communications — each approved
  separately, for a named workspace/target.
- **Limits:** budget/cost ceiling, run frequency, allowed tools, what
  requires human approval before acting.
- **Kill switch:** how the user stops it, and how they'll know it stopped.

Prefer dry-run plans and local queue files before recurring or
event-driven actions. Keep credentials, private exports, and
account-specific automations out of reusable/shared artifacts.

## The Five Components

### 1. Persistent memory
Layered by lifetime: in-session task tracking for the current run;
project memory files (markdown with frontmatter) for cross-session recall;
optionally a structured memory service (entities/relations) when queries
outgrow grep. Rules: keep entries concise and dated; archive rather than
grow unbounded; user corrections outrank agent assertions; never store
secrets. Memory the agent wrote from unverified claims must be marked as
such, or it returns later as false fact.

### 2. Scheduled operations
Distinguish two kinds honestly:
- **Session-scoped loops** (e.g. `/loop 30m check PRs`) — convenient,
  die with the session.
- **External scheduling** (OS cron/systemd/launchd, CI schedules) invoking
  the agent CLI headlessly (`claude -p "…"` in the target directory) —
  survives closed sessions; this is what "runs every morning" requires.

Asking an agent in a one-shot run to "schedule itself" provisions nothing.
Choose schedule, workspace, allowed actions, log destination, and failure
alerting explicitly per job. Start read-only (summaries, monitoring);
grant write actions job by job after the read-only version proves itself.

Useful shapes: weekday standup digest, hourly health/error check, nightly
full test + security scan, pre-meeting prep, weekly quality review. Mind
cost: frequency × model tier is a budget decision, not a default.

### 3. Dispatch / remote runs
Have an authenticated CI job or webhook receiver invoke the agent CLI in a
workspace it owns, producing a reviewable result (PR, report, issue).
There is no magic public dispatch endpoint to assume — the entrypoint is
programmatic/headless CLI mode, triggered by infrastructure you control
and authenticate. Webhook → authenticated runner → headless agent →
reviewable artifact is the pattern; unauthenticated triggers that run an
agent with tools are an incident waiting for a URL.

### 4. Computer / browser use (optional)
Desktop/browser control needs a separately configured integration running
in an isolated environment; naming a package doesn't supply one. Grant
least privilege, verify with a harmless action first, and keep it out of
scheduled workflows until it's proven interactively. Prefer APIs over
GUI automation wherever an API exists — it's stabler and auditable.

### 5. Task queue
A persistent, human-readable queue (markdown file or structured store)
that survives sessions: active items with context links, completed items
with outcomes, blocked items with the blocker named. The queue is the
contract between the human (who prioritizes) and the harness (which
executes); scheduled runs pull from it rather than inventing work.

## Setup Order

1. **Memory + queue first**, used interactively until recall is trustworthy.
2. **One scheduled read-only job** (digest/monitor) with logging and a
   failure signal; watch it for several runs.
3. **Dispatch path** if event-driven work is needed, authenticated end to end.
4. **Write actions** added per job, each with approval rules and rollback.
5. **Computer use** last, isolated, only if APIs can't do the job.

Verify each layer before stacking the next. If you add an MCP/memory
package, verify the exact package, publisher, and pinned version first —
never register a guessed package name for `npx -y` to execute whatever
appears under it later.

## Example Workflows

- **PR watcher:** every 30 min in work hours — check watched repos, run
  tests on new PRs, draft review comments for human approval, update queue.
- **Research digest:** daily — run saved queries, summarize new findings
  against yesterday's, flag high-priority items, write digest to memory.
- **Meeting prep:** 30 min before events — pull context on attendees and
  recent threads, draft talking points. (Reads private comms: needs that
  specific approval.)

## Verification Gate

The harness is real when: a scheduled job ran unattended and left a log +
output; memory from a previous session was recalled accurately; the queue
reflects reality; cost per run is known; and the kill switch demonstrably
stops it. Report which capabilities are enabled and which were *not*
approved — absence is information.

## Pitfalls

- Session-scoped loops sold as always-on automation.
- Write-capable schedules enabled before read-only versions are trusted.
- Unauthenticated webhook triggers running a tool-using agent.
- Memory growing unbounded and unpruned until recall is noise.
- No failure alerting: the job died three weeks ago, silently.
- Autonomy expanding by drift — new capabilities added without the
  explicit approval the first ones required.

## Reference

Detailed patterns, worked examples, and edge cases: [references/components-and-setup.md](references/components-and-setup.md).
