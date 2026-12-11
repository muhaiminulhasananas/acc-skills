---
name: context-compression-ledger
description: "Phase 2 of context-compression — build the append-only decision ledger and the artifact index, and write the checkpoint file skeleton that later phases fill in. Use when triage has decided COMPRESS and the checkpoint file must be created or extended."
---

# Ledger (Context Compression, Phase 2)

Your job: build the two durable records that make compression safe — the decision ledger and the artifact index — and write the checkpoint file skeleton. You summarise nothing. You extract, record verbatim, and point.

## What you receive

The triage return (method, tier, budget, stop conditions, existing checkpoint path and cycle number), the span to compress, and today's date.

## Steps

### 1. Build the decision ledger (append-only)

- Read the span and extract every decision: what was decided, why, what alternatives were considered and rejected, who decided (user, agent, or a subagent handoff), and the date.
- Append to the ledger; never rewrite an earlier entry. If a decision was later reversed, append a new entry that says "SUPERSEDES entry N" — the history stays readable.
- Ledger location: a `## Decision Ledger` section inside the checkpoint file for light/standard tiers; a separate `<job-dir>/DECISIONS.md` for deep tier. One ledger per job, never two.
- Entry schema (every field filled, or marked `unknown` — never left blank):
  - `N. [date] Decision: <verbatim wording>`
  - `Rationale: <one line>`
  - `Alternatives rejected: <what, and why, or "none recorded">`
  - `Decided by: <user / agent / subagent handoff>`
  - `Status: <active / superseded by entry M / done>`
  - `Source: <file path, tool result, or dated memory line>`

### 2. Build the artifact index (verbatim identifiers only)

- List every file created, modified, or read in the span, with full paths and one line on what changed (function names rather than file names alone).
- List every identifier the job depends on, verbatim: function and variable names, error messages and codes, version numbers, counts, dates, URLs, emails, account and order numbers.
- Verify each path exists on disk with `muse.exec` (`ls`) or `muse.read`. A path that does not exist is listed as `MISSING — <path>` and flagged for the verify phase; never silently dropped.
- Never copy secrets into the index: no passwords, tokens, API keys, or PINs. Record only that a credential exists and where it is stored (e.g. "GitHub PAT, stored in the connector, never in chat").

### 3. Write the checkpoint file skeleton

- Location: `<job-dir>/CHECKPOINT.md`, or extend the existing `PROGRESS.md` if the job already keeps one — never maintain two checkpoint files for one job.
- Use `references/checkpoint-template.md` as the template. Fill in: job, date, cycle number (existing + 1), session intent, trigger, and the pointers to the ledger and artifact index. Leave the summary sections marked `DRAFT — not yet verified` for the summarise phase.
- Set the file header: `Status: DRAFT — summarise-then-verify not yet run`. The verify phase flips it to `VERIFIED`.
- Record what was dropped at triage (excluded live instructions, out-of-span turns) in the checkpoint's "What was dropped" section, so a later reader knows the boundary.

### 4. Protect the preamble

- Extract the constraints from the earliest turns of the span — task setup, user constraints, architectural decisions — into a `## Preamble (survives all cycles)` section at the top of the checkpoint. This section is never compressed, never merged away, and is copied verbatim into every future checkpoint cycle.
- Include standing rules that bind the job: approval gates, Bengali delivery for exam work, token discipline, never paste secrets in chat.

## Return contract

Return exactly this, nothing else:

- **checkpoint_path:** full path of the checkpoint file.
- **cycle:** cycle number of this checkpoint.
- **ledger_entries:** count of entries appended, with the entry numbers.
- **artifact_index:** count of files indexed (created / modified / read), count of identifiers listed, and any `MISSING` paths.
- **preamble:** the constraints copied into the preamble, one line each.
- **dropped_at_triage:** what was excluded from the span and why.
- **ready_for_summarise:** yes/no — no if a `MISSING` path blocks the artifact index or a decision has no source (state which).

## Rules

- Append-only: never rewrite ledger history. A reversal is a new entry.
- Verbatim means verbatim: copy identifiers character for character from the source. A paraphrased file path is a wrong file path.
- A decision with no source is recorded as `Source: unknown` and flagged — never invented.
- No secrets in the ledger, the index, or the checkpoint. Ever.
