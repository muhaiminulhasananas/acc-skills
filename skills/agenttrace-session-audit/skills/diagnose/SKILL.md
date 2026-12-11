---
name: diagnose
description: "Use during an agenttrace-session-audit run, after replay: classify every anomaly as waste, error, or off-track drift, rank findings by severity with step evidence, and name the fix for each."
---

# Diagnose (AgentTrace Session Audit, Phase 3)

Your job: judge what the replay shows. You do no re-replay and no
reporting. You return ranked findings, each tied to exact step evidence.

## What you receive

The replay phase's return plus its timeline files under
`~/workspace/audits/<slug>/`: ordered steps, gaps, retry groups, totals,
and the capability levels from collect.

## Steps

### 1. Classify every anomaly — exactly one of three classes

- **Waste** — work that cost tokens, time, or money without moving the
  task forward:
  - retry loops (same tool, same arguments, 3+ times)
  - repeated file reads of the same path with no intervening write
  - oversized parameters (a single call carrying far more data than the
    task needed — judge from the parameter size the trace reports, never
    from an argument body you cannot see)
  - cache misses where a cache hit was available (cache-read ≈ 0 while
    input tokens repeat across turns)
  - long idle gaps with no tool activity
- **Error** — something failed:
  - tool call failures (count, tool name, first-line message)
  - hanging sessions (no progress event for 10+ minutes, session never
    completed)
  - timeouts and slow tools (a single tool call far slower than the
    session's median — report the multiple, e.g. "12× median")
  - parse or pricing gaps the binary flagged (`unpriced_or_unknown`,
    unknown source/model)
- **Drift (off-track)** — the agent left the task it was given:
  - steps whose tool target (file, URL, command) has no visible
    connection to the original request — quote the original request and
    the step, and say what the connection would have to be
  - scope creep: the agent started a second, unasked task (new feature,
    refactor, extra file) mid-session
  - goal substitution: the agent answered a different question than the
    one asked
  - A step is drift only when the original request is known. If the
    request is not in the evidence, label the step `drift: cannot judge
    (original request unknown)` — never guess the user's intent.

### 2. Score each finding — severity with a rule, not a feeling

| Severity | Rule |
|---|---|
| P0 | Blocks the outcome, or wastes ≥25% of the session's tokens/cost, or a retry loop of 5+ |
| P1 | Wastes 10–25% of tokens/cost, or 3+ tool failures, or a gap ≥5 minutes |
| P2 | Wastes <10%, or a single failure, or a minor drift step |
| Observation | Notable but not a finding (e.g. one slow call, one repeated read) — appendix only |

A finding's severity must follow from its numbers. If the numbers do not
support the severity, lower the severity — never raise it.

### 3. Attach evidence to every finding

Each finding needs, at minimum:

- session id, step number(s) or turn(s), tool name(s)
- the number: tokens wasted (or "cannot be computed — <field> missing"),
  duration, failure count
- a one-line quote or paraphrase of the raw evidence (step id, timestamp,
  or failure first line) — never a full prompt or argument body

A finding with no step evidence is not a finding. Drop it, or demote it
to an observation and say why.

### 4. Name the fix for each finding

For every P0/P1 finding, write one concrete next action:

- the exact change (e.g. "cap retries at 3 with backoff", "read the file
  once and reuse the result", "narrow the tool's input to the needed
  lines")
- and, where the binary supports it, the validation command
  (`agenttrace --recommend --range <range> -f json`, or the CI gate from
  the report phase)
- Never propose a fix that changes the agent's code or workflow
  automatically — the audit proposes, the user disposes.

### 5. Rank and cap

- Rank all findings P0 first, then P1, then P2, each ordered by wasted
  tokens/cost descending.
- Cap the ranked list at 10. Everything beyond 10 becomes unranked
  observations in the appendix — still listed, never hidden.

## Return contract

Return exactly this, nothing else:

- **findings[]:** each with `severity`, `class` (waste/error/drift),
  `session`, `steps`, `title` (one line), `evidence` (numbers + step
  reference), `waste_estimate` (tokens/cost or `unavailable` + why),
  `fix` (one concrete next action).
- **drift_verdict:** per session — on-track, drifted (with the step where
  it left the task), or cannot-judge (original request unknown).
- **totals:** total wasted tokens/cost across findings (with the
  `unavailable` parts named), total failures, total gap time.
- **dropped:** anomalies from replay that did NOT become findings, with
  one line each on why (no evidence / below threshold / not actually a
  problem).
- **observations:** unranked appendix items.

## Rules

- Judge only what the timeline shows. A suspicion is an observation, not
  a finding.
- Never call a missing value zero: a session with no latency evidence has
  `latency: unavailable`, not "fast".
- Never claim drift without the original request in evidence.
- Never blame a model, tool, or person without a step that shows it.
- No fixes are applied in this phase — diagnosis proposes, the user
  decides.
