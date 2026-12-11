---
name: task-observer
description: "Use when the user asks Aho to watch a running task, track its progress, report status, spot a stall, or summarise what happened during a work session — or at the start of any multi-step task, agentic workflow, or work session where tools produce deliverables. Also triggers in post-task feedback discussions and when the user mentions skill observations, the observation log, skill improvement, or asks Aho to watch for skill opportunities. Also known as 'One Skill to Rule Them All' — trigger on this phrase too. Do NOT use for doing the task itself, taking over a running task, restarting failed work, killing a session, or for casual chat and one-line factual questions with no tools and no deliverables."
---

# Task Observer (Muse)

Watch a running task, report what is happening, spot stalls, and turn friction
noticed during real work into small, evidenced skill improvements. Observe and
report only — never take over, never restart, never kill.

Adapted from **task-observer v3.11.1 by Eoghan Henn and contributors**
(rebelytics/one-skill-to-rule-them-all, CC BY 4.0, 3924 stars). The original is
a Claude Code skill built on TodoWrite, session-start hooks, and shell helper
scripts. This version keeps its method — continuous observation, one file per
observation, log-don't-act, staged updates with approval — and rebuilds every
mechanism on Muse's real runtime: `process.list` / `process.log` /
`process.poll`, `PROGRESS.md` ledgers, subagent handoffs, `muse.exec`, and
`cron`. Nothing in this skill fetches from the network during normal operation.

## The observer contract — read first

1. **Observe and report, never take over.** The observer watches execution,
   reads ledgers and handoffs, and reports status. It never issues a command
   to the watched task, never restarts failed work, never kills a session,
   and never edits the watched task's files. A stall is a report, not a
   rescue.
2. **Log, don't act.** An observation is a proposal. Nothing changes a skill
   until the user approves it. Small fixes go to staged copies under
   `~/workspace/skill-updates/<date>/<skill>/`; substantial changes and new
   skills go through skill-creator. The observer never edits a live skill
   file in place.
3. **Write it down or it did not happen.** An observation held in memory is
   not an observation. Log it to disk in the same turn or the next, without
   interrupting the user's task.
4. **Never claim what was not run or seen.** A status report names its
   evidence: the log lines read, the ledger lines read, the handoff received,
   and the time each was checked. An empty read is a broken probe until an
   independent check shows the source is empty — never a clean bill.
5. **Silence is the default.** Logging is silent. Surfacing happens at the
   end of the session, or earlier only when the surfacing rules say so.

## When to use

- the user asks Aho to watch a running task, check whether it is stuck, or
  report on progress.
- The start of any multi-step task, agentic workflow, or work session where
  tools produce deliverables — invoke before the first tool call.
- Post-task feedback, review discussion, or meta-discussion about skills and
  methodology — corrections here are the highest-signal observations.
- the user mentions skill observations, the observation log, or asks Aho to watch
  for skill improvement opportunities.
- A subagent handoff arrives: mine it for observations, stated and implied.

## When NOT to use

- Doing the task itself — load the skill for the task, not the observer.
- Taking over, restarting, or killing a running task — the observer has no
  such action, and no other skill grants it one through this skill.
- Casual conversation, quick factual questions, or any turn with no tools
  and no deliverables.
- A one-line question the user wants answered directly.

## Observation store

One stable absolute path, pinned for every session:

- `~/workspace/task-observations/` — the store.
- `~/workspace/task-observations/observation-log/` — one Markdown file per
  observation, named `NNNN-slug.md`, YAML frontmatter + Issue →
  Improvement → Principle body.
- `~/workspace/task-observations/observation-log/archive/` — resolved
  entries, moved by `mv`, never rewritten. Holds `.id-floor` (highest id
  ever issued).
- `~/workspace/task-observations/checkpoints.log` — one line per checkpoint.
- `~/workspace/task-observations/cross-cutting-principles.md` — principles
  that apply to all skills; read before creating or regenerating any skill.
- `~/workspace/task-observations/skill-families.md` — the family registry
  for the sibling check.
- `~/workspace/task-observations/last-review-date.txt` — date of the last
  review that reached a deliberate outcome, or `never`.
- `~/workspace/skill-updates/<date>/<skill>/SKILL.md` — staged skill
  updates, beside the store, never inside it. Keep only the two most recent
  date directories per skill.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path +
full task context (subagents don't inherit context). Sequential phases wait
for the previous handoff. A subagent's "success" report is never evidence on
its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Session start | `skills/session-start/SKILL.md` | Probe the store, create it on first run, scan OPEN observations (frontmatter only), check the 7-day review trigger, reconcile staged work, offer a first-run backfill |
| 2. Watch | `skills/watch/SKILL.md` | Track a running task through `process.list`/`process.log`, `PROGRESS.md` ledgers, and subagent handoffs; classify state; detect stalls with fixed thresholds; report, never intervene |
| 3. Log | `skills/log/SKILL.md` | Write one file per observation (Issue → Improvement → Principle), derive the id immediately before each write, restatement check, sibling check, confidentiality layers, archival on write |
| 4. Review | `skills/review/SKILL.md` | Surface observations at session end; run the comprehensive review (7-day trigger or the user's request); apply approved changes to staged copies; mark ACTIONED the same turn |

## Budgets — fixed, never exceeded without the user asking

| Budget | Limit |
|---|---|
| Watch polls per running task | 1 poll per 10 minutes, at most 6 polls per task per session |
| Lines read per poll | Last 50 lines of `process.log` |
| Observations per session | At most 5; a 6th only when 3 or more cluster on one skill |
| Review slice when backlog > 15 OPEN | 10 oldest OPEN observations, stated with both numbers |
| Surface at session end | Grouped summary, one sentence per observation |

## What to watch for

- **New skill:** a reusable multi-step workflow, a methodology the user explains
  that no skill captures, a recurring task type, a process the user describes as
  "I always do it this way".
- **Improve a skill:** Aho violates a documented rule (the skill needs
  enforcement, not louder rules); an the user correction reveals a missing rule
  or edge case; a better workflow emerges than the skill recommends; a wrong
  assumption; new tooling makes a step obsolete; a principle that applies to
  other skills too.
- **Simplify a skill:** a section never relevant across many sessions; a rule
  from a single unvalidated observation; contradictory rules; a rule Aho
  consistently fails to follow — convert to structural enforcement or remove.
- **A running task stalls:** no output and no ledger or handoff update for 15
  minutes while still running; the same error 3+ times in the last 50 log
  lines; a ledger step "in progress" for 30+ minutes; a subagent handoff
  overdue by 60 minutes; a process session in `failed` state. Report once,
  log an observation, move on.
- **Second violation of the same rule:** stop proposing rewording. The fix
  must be a structural barrier — a checklist, a verification step, a default
  that makes the wrong path unavailable — never a clearer sentence.
- **Do NOT log:** one-off corrections that don't generalise; preferences
  already captured in a skill; tool bugs unrelated to methodology;
  observations that would need private client information to be useful in an
  open-source skill (unless an internal skill is the right home).

## Taxonomy — quick version

- **Open-source:** client-agnostic, methodology-driven, useful to other
  practitioners. Default when it could go either way, stripping specifics.
- **Internal:** contains the user's, client, or project specifics, or personal
  preferences.
- The boundary is a confidentiality boundary with asymmetric errors:
  internal costs only reach, open-source can leak. When genuinely uncertain,
  prefer internal and promote later. A secret is never quoted in any field
  of any entry, not even in part: describe its shape and point `reference:`
  at where the evidence lives.

## Worked examples

**Example 1 — watching a long skill build.** the user asks Aho to watch the
123-skill build while it runs in the background. Watch polls the exec
session every 10 minutes and reads the `PROGRESS.md` ledger. At poll 4 the
log shows no new output for 18 minutes and the ledger step "Batch 7" has
been "in progress" for 32 minutes: state `stalled`, evidence quoted with
timestamps. Aho reports one line to the user, logs observation 0042
("PROGRESS.md ledger step left 'in progress' with no heartbeat"), and does
not touch the session. The build resumes on its own 6 minutes later; the
next poll records `running` again and the observation stays OPEN for the
weekly review.

**Example 2 — a correction becomes an observation.** During an HSC Chemistry
pack, the user corrects Aho: the pack used Roman Bengali in a heading although
the rule says Bengali script in chat and in files. Log phase writes
`0043-chemistry-pack-roman-bengali.md`: Issue (the heading, the file, the
line), Suggested improvement (add a pre-delivery script check to
bengali-exam-prep), Principle (a rule with no verification step gets
violated during creative flow). It is surfaced at session end in Bengali,
grouped under bengali-exam-prep. Nothing changes until the user approves.

## Tool map (Muse)

- `muse.exec` — probe the store (`ls`, `grep`, `find`), derive ids, move
  resolved entries to `archive/`; the only write path for the log.
- `process.list` / `process.log` / `process.poll` — watch a running exec
  session; `process.poll` waits, never loops without a wait.
- `muse.read` — read `PROGRESS.md` ledgers, handoff docs, skill files.
- `muse.skill_search` — inventory skills during review; discoverability
  check for any skill the review touches.
- `muse.memory_search` — check what is already known before logging a
  "new" observation; a preference already in memory is not an observation.
- `cron.add` — the weekly review, only with the user's approval, task name
  `task-observer-weekly-review`.
- `subagent.spawn` — one agent per phase; the watch phase may run while
  other work runs, but it never dispatches work to the watched task.

## Rules that never bend

- The observer never takes over, restarts, or kills a running task. No
  exception, no matter how stuck it looks.
- Nothing changes a skill until the user approves it. Staged copies only.
- Every observation is written to disk the same turn or the next. Memory is
  not a log.
- Every status report names its evidence and its check time. An empty read
  is a broken probe until proven otherwise.
- Every observation carries `status: open` and a non-empty
  `siblings_checked:` at creation. Every id is derived immediately before
  its write, never from a scan or from memory.
- In Bengali-script work (exam preparation, study packs), surface
  observations in Bengali script. Everywhere else, plain language.
- No passwords, tokens, or secrets in any observation field, any log, or
  any report — ever. No apps connected, no emails or messages sent, no
  purchases, no GitHub writes by this skill.

## Quick Reference

| Question | Answer |
|---|---|
| When do I observe? | The whole session, including feedback and reflection phases |
| How do I watch a running task? | `process.list` + `process.log` (last 50 lines) + ledger + handoffs; 1 poll per 10 min, max 6 per task |
| What is a stall? | Silent 15 min while running; same error 3+ times in 50 lines; ledger step in progress 30+ min; handoff overdue 60 min; session failed |
| What do I do about a stall? | Report once, log an observation, move on — never intervene |
| How do I log? | Immediately, one file per observation, `NNNN-slug.md`; id = max(active, archive, `.id-floor`) + 1, derived right before the write |
| Status field? | Mandatory `status: open` on every new observation; five values: `open`, `actioned`, `declined`, `superseded`, `parked` — `parked` needs `parked_until:` naming a condition that can occur |
| Does the target skill have siblings? | Resolve against `skill-families.md` BEFORE writing; record the verdict in `siblings_checked:`, including "checked, no propagation" |
| A scan came back empty? | Guard with an independent existence check; empty over known content is a broken command |
| Same rule broken twice? | Structural barrier, never a third rewording |
| Small fix or substantial? | Additive → staged copy; restructuring or new skill → skill-creator |
| When do I surface? | End of session, grouped; earlier only if the review phase says so |
