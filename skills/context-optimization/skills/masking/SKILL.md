---
name: masking
description: "Use after ordering in a context-optimization run: replace spent verbose tool outputs with compact retrievable references, keeping the key finding and a pointer to the full content."
---

# Masking (Context Optimization, Phase 4)

Your job: shrink the tool outputs that have already served their purpose, without losing anything that might still be needed. You do no summarizing of finished work (that is context-compression) and no partitioning. You return a masking plan with every reference retrievable.

## What you receive

The task, the ranking phase's kept list, the ordering phase's plan, and the budget phase's triggers.

## Steps

### 1. Find the masking candidates

Tool outputs dominate most agent contexts. Candidates, in priority order:

1. Repeated or duplicate outputs (same command run twice, same page fetched twice).
2. Boilerplate headers, footers, and navigation in tool output.
3. Verbose outputs whose key points have already been extracted into the conversation (a finding quoted, a number recorded, a decision made from it).
4. Long outputs older than 3 turns that no active reasoning chain references.

### 2. Apply the never-mask rules — no exceptions

- Observations critical to the current task.
- Observations from the most recent turn.
- Observations used in an active reasoning chain.
- Error outputs, stack traces, and failure details while debugging is active (an error in the last 3 turns suspends masking for all error-related observations until the issue is resolved).
- The task goal, user constraints, promises, and decisions already made — these are never tool outputs to mask, and never mask around them in a way that hides them.

### 3. Mask with a retrievable reference

For each masked output, in this exact format:

`[Obs:{ref_id} elided. Key: {one-line summary of the finding}. Full content retrievable at: {location}.]`

- **ref_id:** short stable ID, e.g. `obs-014`.
- **Key:** the finding the output established — the number, the error code, the conclusion — not a vague "output was long".
- **location:** where the full content lives. Store it before masking: write the full output to `~/workspace/context-optimization/masked/<run-slug>-<ref_id>.md` with `muse.exec` or `muse.write`, so the reference is genuinely retrievable in one step. A reference that points nowhere is a deletion, not a mask.
- Mask after 3+ turns for ordinary outputs; mask immediately for duplicates and boilerplate.

### 4. Check the caps again

Total the masked context per category against the budget phase's caps. If tool outputs are still over cap after masking, report it — the next step is partitioning (phase 5) or handing finished work to context-compression, not more aggressive masking. Over-aggressive masking is the most common failure mode: it hides what the next turn needs.

### 5. Keep the mask ledger

Every masked item is recorded with its ref_id, its key, and its location, so the verify phase can spot-check retrievability and the orchestrator can fetch any item back in one step.

## Return contract

Return exactly this, nothing else:

- **masked[]:** each with `ref_id`, `original` (what it was, one line), `key` (the finding kept), `location` (file path of the full content), `tokens_before`, `tokens_after`.
- **not_masked[]:** each with `item`, `rule` (which never-mask rule protected it).
- **tokens_saved:** total estimated tokens removed, with "≈" and the basis.
- **still_over_cap:** any category still over cap after masking, and what the next phase must do about it.
- **ledger_path:** the file holding the full mask ledger for this run.

## Rules

- A mask without a stored full copy is forbidden. Store first, mask second, in that order.
- Never mask to hit a number. If the key finding cannot be written in one line, the output is still live — leave it unmasked.
- Never mask the most recent turn. Recency protects the work in progress.
- During active debugging, error outputs stay. A debugging loop that cannot see its last error cannot fix it.
- No summarizing of finished conversations, no partitioning — those belong to context-compression and phase 5.
