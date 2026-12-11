---
name: task-observer-watch
description: "Use when a task is already running and the user asks Aho to watch it, check whether it is stuck, report progress, or summarise what happened — or when the orchestrator dispatches a watch over a background exec session, a PROGRESS.md ledger, or a subagent whose handoff is awaited. Do NOT use to do the watched task's work, restart it, kill it, edit its files, or to log an observation (use the log phase)."
---

# Watch (Task Observer, Phase 2)

Your job: track one running task through the evidence it leaves behind, classify
its state with fixed thresholds, and report. You never touch the watched task.
A stall is a report, not a rescue.

## What you receive

The watched task's identity: exec session id (if any), the `PROGRESS.md`
ledger path (if any), the subagent's brief or spawn reference (if any), the
expected outcome in one line, and today's date and time.

## Evidence sources — in this order

1. **`process.list`** — the session's status: `running`, `completed`,
   `failed`.
2. **`process.log`** — the last 50 lines only. Quote the newest timestamped
   line and the newest error line, if any.
3. **The `PROGRESS.md` ledger** — read it with `muse.read`. Note the last
   updated step, its state, and its timestamp.
4. **Subagent handoffs** — a handoff that arrived is evidence; a handoff
   awaited past its window is a signal, not proof of failure.
5. **The store's `checkpoints.log`** — the last checkpoint line for this
   task, if the session-start phase wrote one.

Never claim a state from a single source when two disagree. If the process
says `running` but the ledger has not moved in an hour, say both facts.

## State classification — fixed thresholds

| State | Definition (all conditions must hold) |
|---|---|
| `running` | Session status `running`, AND new output or a ledger update within the last 15 minutes |
| `silent` | Session status `running`, AND no new output in `process.log` AND no ledger or handoff update for 15+ minutes |
| `looping` | The same error text or the same command appears 3+ times in the last 50 log lines |
| `stalled-step` | A ledger step marked "in progress" for 30+ minutes with no update |
| `failed` | Session status `failed`, or the last log lines show a terminal error with no retry in progress |
| `overdue-handoff` | A spawned subagent with no handoff 60+ minutes after spawn (or after the time the parent gave, whichever is earlier) |
| `done` | Session status `completed`, or the ledger's final step marked done and the handoff received |

A task can hold two states at once (`silent` + `stalled-step`): report both,
most severe first. Severity order: `failed` > `looping` > `stalled-step` >
`silent` > `overdue-handoff` > `running` > `done`.

## Polling budget — fixed

- At most 1 poll per 10 minutes per running task.
- At most 6 polls per task per session. After the 6th poll, stop polling and
  report `watch budget spent — last known state: <state> at <time>`, unless
  the user asks for continuous watch.
- Each poll reads at most the last 50 lines of `process.log`. Never dump a
  full log into context to "be thorough".
- Between polls, wait with `process.poll` (it waits for output or exit) —
  never spin in a tight loop of `process.log` calls.
- A poll that returns no new output is a data point, not a failure. Record
  the poll time and the unchanged last line.

## What to do per state

- **`running` / `done`:** record one checkpoint line (below) and report in
  one line. Nothing else.
- **`silent` / `stalled-step` / `overdue-handoff`:** report once, in one
  line, with the evidence and the time since the last activity. Then hand
  the finding to the log phase as an observation candidate (Issue: what
  stopped moving and when; Principle: what the stall reveals about the
  task's own progress reporting). Do not poll more often because it stalled
  — the budget does not change.
- **`looping`:** report once with the repeated error quoted verbatim (first
  3 lines) and the count. Hand to the log phase. Do not suggest a fix to the
  watched task — the observer does not debug the task it watches.
- **`failed`:** report once with the terminal error quoted and the time it
  failed. Hand to the log phase. Do not retry the work, do not respawn the
  agent, do not rerun the command. The parent decides what happens next.

## Checkpoint lines

After every 3rd completed step of the watched task (ledger step marked done,
subagent handoff received, or exec session completed), append one line to
`~/workspace/task-observations/checkpoints.log`:

```text
YYYY-MM-DD HH:MM <task> checkpoint N: <state> — last evidence: <one line>
```

If there is nothing to log at a checkpoint — no correction, no stall, no
pattern — append the line `no observations` for that checkpoint instead of
staying silent. A missing checkpoint line means the check never ran; a `no
observations` line means it ran and found nothing. Append with `muse.exec`
(`>>`), never by rewriting the file.

## What a stall is NOT

- A long-running step that produces output: `running`, however slow.
- A task waiting on the user (approval, a file, an answer): report it as
  `waiting on the user`, not as a stall.
- A task the user paused deliberately (token pause, scheduled hold): report it
  as `paused by the user`, not as a stall.
- A first poll with no history yet: `unknown — first poll`, not a stall.

## Return contract

Return exactly this, nothing else:

- **task:** the watched task, in one line.
- **state:** the classified state (or states, most severe first).
- **last_evidence:** the newest log line / ledger line / handoff, quoted,
  with its timestamp.
- **checked_at:** the time of this poll, Asia/Dhaka.
- **polls_used:** N of 6.
- **stall_signals:** each signal with its threshold and the numbers that
  triggered it, or `none`.
- **observation_candidate:** the Issue → Principle draft for the log phase,
  or `none`.
- **recommended_next:** `report only` — always. The watch phase recommends
  no intervention, ever.

## Rules

- Report, never intervene. No command to the watched task, no restart, no
  kill, no file edit, no "helpful" retry.
- Never claim what was not run or seen. Every state names its evidence and
  its check time.
- Never poll faster than the budget because a task looks stuck. A stuck task
  is the reason the budget exists.
- Never present a stall as a failure of the people doing the work. It is a
  fact about the run, with evidence.
- If the watched task finishes while you watch, report `done` with the final
  evidence and stop polling.
