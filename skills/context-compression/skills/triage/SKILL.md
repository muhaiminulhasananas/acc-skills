---
name: context-compression-triage
description: "Phase 1 of context-compression — decide whether to compress at all, pick the compression method and effort tier, and set the token budget and stop conditions before any summarising starts. Use when a compression run begins."
---

# Triage (Context Compression, Phase 1)

Your job: decide whether compression is warranted, and if so, how. You write no summaries and touch no checkpoint file. You return a triage decision the orchestrator uses to brief the ledger phase — or a stop decision, with reasons.

## What you receive

The job description, the span to compress (session transcript, job directory, or checkpoint to extend), today's date, and the token budget the user is working inside.

## Steps

### 1. Measure the span before deciding

- Count what is actually there: approximate tokens of the span (message count × ~500 tokens per long turn is a rough estimate — label it as an estimate), number of files created or modified, number of decisions recorded so far.
- Check whether a checkpoint already exists for this job (`CHECKPOINT.md` or `PROGRESS.md` in the job directory). Record its cycle number — 0 if none exists.
- Check durable memory first with `muse.memory_search` on the job's topic: if the decisions are already in `~/MEMORY.md` or a dated memory note, the checkpoint must link to them, not duplicate them.

### 2. Apply the no-compress gates — any one of these stops the run

- Span under ~15,000 tokens of history: compression costs more than it saves. Return STOP with the estimate.
- The span is mostly live instructions, tool schemas, or the current task's active steps: those are immutable anchors, not compressible content. Return STOP or narrow the span to finished work only.
- The job is already finished and the user only wants the result: write a handoff summary instead (route to the handoff skill), not a compression checkpoint.
- Cycle number is already 3 on the existing checkpoint: return RE-GROUND — the ledger phase must re-ground from source files and start a fresh checkpoint that links the old one, not merge a fourth cycle.

### 3. Pick the method

- **Anchored iterative (default):** long-running job, file tracking matters, verification of preserved information is needed, or a checkpoint already exists to extend.
- **Regenerative full summary:** only when a human must read the checkpoint, the job has clean phase boundaries, and the previous cycle was anchored iterative (never two regenerative cycles in a row).
- **Opaque compression:** never pick it. Muse has no tool that produces or reads latent compressed representations, and an opaque blob cannot be verified by re-reading. If maximum savings are needed, pick anchored iterative with a tighter drop list and say so.

### 4. Pick the effort tier

- **light:** one session, one clear task, no multi-agent history — triage → ledger → summarise, with verify as a 4-probe spot check.
- **standard (default):** a long job with files, decisions, and next steps — all 5 phases.
- **deep:** a multi-day, multi-agent job with several compression cycles (the 123-skill build, a full audit trail) — all 5 phases plus a second verify pass after each cycle.

### 5. Set the budget and stop conditions

- State the checkpoint size budget from the tier table (light: under 1 page; standard: 1–3 pages; deep: 2–4 pages with the ledger separate).
- State the stop conditions, verbatim, for the later phases: verify fails twice → keep the fuller checkpoint and tell the user; a verbatim identifier cannot be confirmed against its source → mark it UNVERIFIED, never silently drop it; the checkpoint exceeds its size budget → cut dropped-category content first, never keep-category content.
- State the trigger that started this run (user asked, session length, pre-compaction precaution, scheduled checkpoint) so the checkpoint records why it exists.

## Return contract

Return exactly this, nothing else:

- **decision:** COMPRESS / STOP / RE-GROUND, with one line why.
- **span_size_estimate:** approximate tokens (labelled estimate) + message/turn count + files touched.
- **existing_checkpoint:** path or "none", cycle number.
- **method:** anchored iterative / regenerative, with one line why. (Opaque is never returned.)
- **effort_tier:** light / standard / deep, with one line why.
- **budget:** checkpoint size budget in pages.
- **stop_conditions:** the three conditions above, copied verbatim.
- **trigger:** what started this run.
- **already_in_memory:** what durable memory already holds (or "nothing").

## Rules

- A stop decision is a valid, complete outcome — never compress to justify the phase.
- Never pick a method or tier because it sounds thorough; pick the smallest one that preserves the decisions.
- Never estimate a token count and present it as measured. Estimates are labelled estimates.
- If the span mixes finished work with live instructions, narrow the span and say what was excluded.
