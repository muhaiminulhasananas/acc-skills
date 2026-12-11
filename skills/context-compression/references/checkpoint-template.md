# Checkpoint Template

Copy this file to `<job-dir>/CHECKPOINT.md` (or merge it into the job's existing `PROGRESS.md` — never maintain two checkpoint files for one job). Fill every section; mark anything unknown as `unknown` rather than leaving it blank. Keep the header status accurate: `DRAFT` until verify passes, then `VERIFIED`.

```markdown
# Checkpoint — <job name>

Status: DRAFT — summarise-then-verify not yet run
Job: <one line: what the job is, who it is for>
Date: <YYYY-MM-DD>
Cycle: <N> (method: anchored iterative / regenerative)
Trigger: <what started this compression run>
Tier: light / standard / deep

## Resume Brief — read this first

- Job in one line: <...>
- Where we are: <2–3 lines, verbatim numbers>
- Next step: <single next action, owner, approval needed>
- Decisions that bind the next step: <ledger entry numbers>
- Open questions and risks: <...>
- What this checkpoint cannot answer: <...>
- Read first: <3–5 full file paths>

## Preamble (survives all cycles)

- <constraint from the earliest turns, verbatim — task setup, user constraints, architectural decisions>
- <standing rules that bind the job: approval gates, Bengali delivery for exam work, token discipline, never paste secrets in chat>

## Session Intent

<What the user is trying to accomplish, in one paragraph or less.>

## Decision Ledger

Pointer: entries live here for light/standard tiers, or in `<job-dir>/DECISIONS.md` for deep tier.

- 1. [YYYY-MM-DD] Decision: <verbatim wording>
  Rationale: <one line>
  Alternatives rejected: <what, and why, or "none recorded">
  Decided by: <user / agent / subagent handoff>
  Status: <active / superseded by entry M / done>
  Source: <file path, tool result, or dated memory line>

## Artifact Index

### Files Created

- path: <full path> — <what was created, function names where relevant>

### Files Modified

- path: <full path> — <what changed, function names rather than file names alone>

### Files Read (Not Modified)

- path: <full path>

### Verbatim Identifiers

- <identifier> — cited in <file path or source>
- (No passwords, tokens, API keys, or PINs. Ever. Record only that a credential exists and where it is stored.)

## Current State

- <verifiable state, with numbers: counts, test results, scores, deadlines>
- <what is done, what is in progress, what is blocked>

## Next Steps

1. <next action, owner, approval needed if any>
2. <...>

## Open Questions

- <question> — <who can answer it, or "unknown">

## Risks

- <risk> — <what breaks if it is guessed wrong>

## What Was Dropped

- <category of dropped content, e.g. "greetings and status pings, 14 turns">
- <superseded draft, with pointer to the final version>

## What Was Not Checked

- <claim or gap that could not be confirmed against a source>
- <UNVERIFIED: ...>

## Footer

- Cycle: <N> | Verify: <VERIFIED date, weakest dimension, scores> | Resume brief: <path>
- Previous checkpoint: <path or "none">
- Handed to memory-curator: <ledger entry numbers + date, or "none">
```

## Filling rules

- Numbers verbatim. A rounded number is a fabricated number.
- Every decision entry carries all six fields or an explicit `unknown`.
- The preamble is copied verbatim into every future cycle. Never compress it, never merge it away.
- Cycle cap: max 3 anchored merges on one checkpoint. After the third cycle, re-ground from the source files and start a fresh checkpoint that links the old one.
- Bengali delivery for study/exam work: checkpoint summaries for HSC Chemistry packs and other exam work are written in Bengali.
