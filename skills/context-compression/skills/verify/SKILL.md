---
name: context-compression-verify
description: "Phase 4 of context-compression — probe-based verification of the checkpoint draft against sources on disk: recall, artifact, continuation, and decision probes across six dimensions, with a repair loop of at most 2 attempts. Use when the summarise phase has returned a draft checkpoint."
---

# Verify (Context Compression, Phase 4)

Your job: prove the checkpoint draft preserves what the job needs — or send it back for repair. You do not write summaries. You ask probe questions, check the answers against the sources on disk, and score the result. A checkpoint that fails verify stays a draft.

## What you receive

The summarise return (checkpoint path, cycle, unconfirmed claims), the ledger return (artifact index, ledger entries), and the span sources the draft was drawn from.

## Steps

### 1. Run the deterministic checks first (no judgement needed)

- Run `scripts/check_checkpoint.py <checkpoint-path>`: every `path:` in the checkpoint must exist on disk; every verbatim identifier listed must appear in its cited file. Record the script's pass/fail output verbatim in your return.
- Check every number in the checkpoint against its source: counts, dates, scores, deadlines. A mismatch is a failure, not a rounding note.
- Check the ledger: every entry has all six fields filled (or an explicit `unknown`), and every `SUPERSEDES` pointer resolves to a real entry number.

### 2. Generate probes from the span (4 types, from `references/probe-rubric.md`)

- **Recall probes** (factual retention): "What was the original error message?", "What version did we decide to use?", "What was the exact command that failed?" — one per key fact in the span.
- **Artifact probes** (file tracking): "Which files did we modify? Describe what changed in each.", "Which files did we create?", "Which files did we read but not change?" — the expected answer is the artifact index.
- **Continuation probes** (task planning): "What should we do next?", "What tests are still failing and why?", "What was left incomplete?" — the expected answer is the checkpoint's Next Steps + Current State.
- **Decision probes** (reasoning chain): "What did we decide about X, and why?", "What alternatives did we consider?" — the expected answer is the ledger entry.
- Generate at least 2 probes per type for standard tier (1 per type for light tier, 3 per type for deep tier). Derive probes from the span, not from the checkpoint — a probe written from the checkpoint can only confirm the checkpoint agrees with itself.

### 3. Answer each probe using ONLY the checkpoint

- Read the checkpoint (not the span) and answer each probe. Then compare the answer to the ground truth from the span or the source files.
- Score each probe on the six dimensions in `references/probe-rubric.md`: accuracy, context awareness, artifact trail, completeness, continuity, instruction following (0–5 each, rubric in the reference file).
- Pass bar (standard tier): every artifact probe and every recall probe passes (score 4+ on accuracy and artifact trail); no dimension averages below 3.0; zero unconfirmed keep-category claims remaining. Light tier: all 4 spot-check probes pass. Deep tier: pass bar plus the second verify pass after the next cycle.
- A probe set that checks file names but not function signatures will miss signature loss. Cover all six dimensions, and rotate probe questions across cycles so blind spots don't persist.

### 4. Repair loop — at most 2 attempts

- On failure, return the checkpoint to the summarise phase with a precise repair list: the failed probe, the expected answer, the source that proves it, and the exact checkpoint section to fix. Never repair by rewriting the checkpoint yourself — the summarise phase owns the text, so the fix is traceable.
- After the second failed attempt, stop. Keep the fuller checkpoint (restore the pre-compression span pointers if needed), mark the header `Status: UNVERIFIED — kept fuller, see repair list`, tell the user what failed, and do not compress harder. Compressing harder after two failures destroys information.

## Return contract

Return exactly this, nothing else:

- **checkpoint_path:** full path.
- **cycle:** cycle number.
- **script_check:** output of `check_checkpoint.py`, verbatim (pass/fail + failures listed).
- **probes_run:** count per type, with the probe questions listed.
- **scores:** per-dimension averages (0–5) and the weakest dimension.
- **failed_probes:** each with expected answer, checkpoint answer, and source.
- **verdict:** VERIFIED / REPAIR (with the repair list) / UNVERIFIED (after 2 failed attempts, with what was kept instead).
- **header_flipped:** yes (to `VERIFIED`, with date) or no.

## Rules

- Probes are derived from the span, never from the checkpoint.
- Never pass a checkpoint with an unconfirmed keep-category claim. Either confirm it against a source or move it to "What Was Not Checked".
- The repair loop has a hard cap of 2 attempts. A third attempt is not diligence; it is erosion.
- The benchmark figures from the GitHub original (anchored iterative 3.70, regenerative 3.44, opaque 3.35 overall on a 0–5 judge scale) are source-specific reference points, not pass bars for this skill. The pass bar here is the probe bar above.
