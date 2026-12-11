---
name: context-compression-resume
description: "Phase 5 of context-compression — resume-after-compaction protocol: write the resume brief a fresh session reads first, run the re-grounding checklist, and hand durable decisions to memory-curator. Use when a verified checkpoint exists and work is about to continue in a new or compacted session."
---

# Resume (Context Compression, Phase 5)

Your job: make the checkpoint usable by a session that never saw the original work. You write the resume brief, you re-ground the job against the files on disk, and you say plainly what the checkpoint cannot answer. You do not start the job's next step — you hand over a verified starting point.

## What you receive

The verify return (checkpoint path, cycle, verdict VERIFIED, scores, weakest dimension), the triage return, and today's date.

## Steps

### 1. Write the resume brief (first thing the next session reads)

- Location: top of the checkpoint file, under `## Resume Brief — read this first`, or a separate `<job-dir>/RESUME.md` that points to the checkpoint when the checkpoint is long. One brief per job.
- Contents, in this order, each one short:
  1. **Job in one line:** what the job is and who it is for.
  2. **Where we are:** current state in 2–3 lines, with verbatim numbers (e.g. "22/123 skills built, Batch 2 complete").
  3. **Next step:** the single next action, with its owner and any approval it needs.
  4. **Decisions that bind the next step:** the 3–5 ledger entries that constrain what happens next, by entry number.
  5. **Open questions and risks:** what is still unknown, and what breaks if it is guessed.
  6. **What this checkpoint cannot answer:** gaps from "What Was Not Checked" — the next session must re-derive these, not assume them.
  7. **Re-grounding pointers:** the 3–5 files to read first (full paths).
- If the job is exam work (HSC Chemistry packs), write the brief in Bengali.

### 2. Run the re-grounding checklist (against disk, not memory)

- Read the checkpoint, then confirm each of these by reading the actual files — a checkpoint entry the files contradict is flagged, not trusted:
  1. Every file in the artifact index still exists at its listed path.
  2. The next-step target (the file to edit, the form to submit, the skill to build) exists and is the version the checkpoint describes.
  3. The exam/submission/deadline dates in the checkpoint match the durable record (`~/MEMORY.md` or the dated note).
  4. The weakest dimension from verify has a named mitigation (e.g. artifact trail weak → re-run `scripts/check_checkpoint.py` and re-read the artifact index before the next edit).
- If any check fails, record the failure in the checkpoint's "What Was Not Checked" section and tell the user — never silently proceed on a contradicted checkpoint.

### 3. Hand durable decisions to memory-curator

- If the checkpoint holds a decision that outlives the job (a standing preference, a rule for future work, a fact about the user), hand it to memory-curator with the ledger entry number and source — the checkpoint is job-scoped and disposable after the job ends; memory is user-scoped and permanent.
- Record in the checkpoint which entries were handed to memory-curator and when, so the handoff is not repeated.

### 4. Close the cycle

- Flip the checkpoint header to `Status: VERIFIED — resume brief ready, <date>`.
- Record the cycle number, the verify scores (weakest dimension), and the resume-brief path in the checkpoint footer, so the next triage phase can read the cycle count at a glance.
- State the re-fetch watch: if the resumed session re-reads files the checkpoint already covers, compression was too aggressive — the next triage run must use a fuller checkpoint and a lighter drop list.

## Return contract

Return exactly this, nothing else:

- **checkpoint_path:** full path.
- **resume_brief_path:** full path (checkpoint itself or separate `RESUME.md`).
- **re-grounding:** the 4 checklist items, each pass/fail with the file or record checked.
- **handed_to_memory:** ledger entries handed to memory-curator (or "none").
- **gaps:** what the checkpoint cannot answer, copied from "What Was Not Checked".
- **next_step:** the single next action, owner, and any approval it needs.
- **ready_to_resume:** yes/no — no if any re-grounding check failed (state which).

## Rules

- The resume brief is the first thing the next session reads. If it cannot be understood without the original transcript, it is not finished.
- Never start the job's next step inside this phase. Hand over, then stop.
- A contradicted checkpoint is flagged and reported, never trusted and never silently fixed.
- Never invent an answer to a gap. A gap is a question for the user or a re-derivation task, stated as such in the brief.
