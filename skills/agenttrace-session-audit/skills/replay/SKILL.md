---
name: replay
description: "Use during an agenttrace-session-audit run, after collect: rebuild the session step-by-step — turns, tool calls, gaps, and retries — into a timeline the diagnosis phase can classify."
---

# Replay (AgentTrace Session Audit, Phase 2)

Your job: rebuild what the agent actually did, in order. You do no
diagnosis ("was this wasteful?") and no verdicts. You return a timeline
with numbers attached to every step.

## What you receive

The collect phase's return: slug, evidence path (raw JSON snapshot or
supplied trace file), sessions in scope with capability levels, scope, and
effort tier.

## Steps

### 1. Pick the replay source

- Binary present: work from the saved `overview.json` plus, for the
  sessions being replayed, `agenttrace --latest -f json` or
  `agenttrace path/to/session-or-export.json -f json` when the session set changes. Prefer
  the saved snapshot — do not re-run expensive scans without a reason.
- No binary: read the supplied trace file directly with `muse.read`
  (JSON/JSONL, transcript, or export). If the file is large, read it in
  bounded chunks and note the chunk boundaries.

### 2. Rebuild the timeline — one session at a time

For each session in scope (quick 1, standard up to 10, deep up to 50),
in chronological order, record:

- **Turns:** turn number, start/end time, model, input / output /
  cache-write / cache-read tokens.
- **Tool calls:** tool name, call id when present, start/end, duration
  when present, success or failure, and the failure message when present
  (first line only — never paste a full error body with secrets).
- **Gaps:** any idle gap between consecutive steps longer than 60 seconds,
  with start, end, and duration.
- **Retries:** consecutive calls to the same tool with the same (or
  near-identical) arguments — count them as one retry group, not as
  separate unrelated calls.
- **Context pressure:** context-window usage when reported; cache-hit
  rate when reported.

### 3. Respect the budgets

- Max 200 steps replayed per session. Beyond that, replay the first 50
  steps, the worst 50 by duration or failure, and the last 50 — and say
  exactly that in your return.
- If a session's capability level is `Aggregate` or `Limited`, do NOT
  reconstruct a step timeline for it: record `timeline: unavailable
  (<level>)` and keep only its totals. A totals-only session has no
  per-step story, and inventing one is the most common audit error.
- Tool Steps are metadata-only: record tool name, duration, and outcome.
  Never claim to have seen a prompt, response, result, or tool-argument
  body — those are not stored in steps.

### 4. Compute the session totals

Per session, from the evidence only:

- Wall-clock duration, total turns, total tool calls, failed tool calls.
- Token totals (input / output / cache-write / cache-read) and estimated
  cost with its pricing status (`catalog_estimate`, `fallback_estimate`,
  `unpriced_or_unknown`).
- Longest single step, longest gap, largest retry group (tool + count).
- Health score when the binary reports one; otherwise `health:
  unavailable`.

### 5. Write the timeline to disk

Save per session under `~/workspace/audits/<slug>/replay-<session-id>.md`
(or `.json` when the session is large): the ordered step list, the gaps,
the retry groups, and the totals. The diagnosis phase reads these files,
never your chat summary alone.

## Return contract

Return exactly this, nothing else:

- **sessions_replayed:** count + list (id, capability level, steps
  replayed / total steps, sampled? yes/no).
- **timelines:** per session — turns, tool calls (name + outcome +
  duration), gaps >60s (start/end/duration), retry groups (tool + count),
  context pressure if reported.
- **totals:** per session — duration, turns, tool calls, failures, tokens,
  estimated cost + pricing status, health if reported.
- **unavailable:** every session/field that could not be replayed, with
  the reason (capability level, missing timestamps, missing file) — never
  silently omitted.
- **timeline_paths:** the files written under `~/workspace/audits/<slug>/`.
- **anomalies_noted:** raw anomalies spotted while replaying (long gap,
  hang, repeated call) listed without a verdict — diagnosis judges them.

## Rules

- Chronological order only. A timeline that reorders steps is worse than
  no timeline.
- Numbers come from the evidence. A duration, token count, or cost with no
  source field behind it is `unavailable`, never zero and never estimated
  by you.
- No verdicts: "this was wasteful" belongs to diagnose, not to replay.
- Local and private: timelines stay under `~/workspace/audits/<slug>/`;
  never upload them.
