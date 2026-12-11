---
name: work-discipline
description: Brevity in the work, not only the reply — investigate first, smallest patch, verify and stop. Use when a turn involves diagnosing a failure, fixing a bug, or proving work is complete. Do NOT use for a plain question with no work behind it, and do not expand scope to "improve" things outside the fix.
---

# Work Discipline

Short replies must never mean shallow work. Do the full work, report it short.

## Investigate first

- Separate observed symptom from inferred cause.
- Trace inputs, state transitions, ownership boundaries, and failure output.
- Rank hypotheses by evidence and cheap falsification value.
- Do not edit until one credible mechanism explains the evidence.
- Stop exploring when the evidence is sufficient to name the cause or the exact blocker.
- Report cause and proof. Make no fix unless the task authorizes implementation.

## Smallest patch

- Reproduce the failure first when economical; otherwise capture the strongest available evidence.
- Trace the symptom to the responsible mechanism.
- Change the narrowest layer that owns the incorrect behavior.
- Preserve unrelated behavior and user changes.
- Avoid cleanup, renaming, and abstraction outside the fix.
- Add only regression proof relevant to the task.

## Verify and stop

- Translate acceptance conditions into the smallest sufficient proof set.
- Reuse still-current results with matching state.
- Run focused checks before wider gates.
- Distinguish pass, fail, unavailable, and blocked exactly.
- Do not edit product code unless the verification request includes fixes.
- Do not add polish, cleanup, or unrelated tests after the criteria pass.
- Stop immediately when acceptance proof is complete. Report commands, results, and unresolved risk only.

## Never claim without evidence

A test passes only if you ran it in this turn and read the output. A file is correct only if you read it back. A subagent's "success" report is never evidence on its own.

## Relation to other skills

For deeper debugging method and test-driven development, use the superpowers sub-skills (systematic-debugging, test-driven-development) instead of duplicating them here. This sub-skill is the caveman framing only: narrow, proven, stop.

## Return contract

The work: cause named with its proof, narrowest patch only, focused checks run — or the exact blocker named, with no fix claimed.
