---
name: pattern-pick
description: "Use after diagnose, when the failure mode and effort tier are known: choose 1-3 patterns from the pattern library, rewrite the prompt with the role+task+constraints skeleton, and show the before/after."
---

# Pattern-Pick (Prompt Engineering Patterns, Phase 2)

Your job: choose the patterns and write the rewrite. You receive the diagnose return; you do not re-diagnose and you do not test — that is phase 5's job.

## What you receive

The diagnose return (job, slots, failure mode, tier, pass bar), the original prompt verbatim, and `references/pattern-library.md` — read it before choosing.

## Steps

### 1. Map the failure mode to patterns

Use this table; do not pick by taste.

| Failure mode | Patterns to apply |
|---|---|
| under-specified | 1 Role+Task+Constraints (mandatory) + 5 Structured output |
| wrong format | 5 Structured output + 2 Few-shot (one example of the exact shape) |
| wrong reasoning | 3 Chain-of-thought + 4 Self-check |
| hallucination | 1 (grounding constraint) + 4 Self-check ("say I don't know") |
| example pollution | 2 Few-shot (replace examples; check format consistency) |
| over-engineered | 6 Progressive disclosure (strip back to the simple version first) |
| tone/language mismatch | 1 (role + language constraint) |
| no failure yet | 1 only — add more patterns only if testing proves a need |

**Maximum 3 patterns in one rewrite.** More than 3 and nobody can tell which one helped. If the table suggests more, apply the first 3 and note the rest as "next iteration if the test fails".

### 2. Rewrite with the skeleton

Every rewrite fills all 6 slots, in this order:

1. **Role:** one line, specific ("You are an HSC Chemistry examiner for the Bangladesh HSC syllabus" — not "You are a helpful assistant").
2. **Task:** one verb, one sentence.
3. **Input:** the material, delimited with markers (e.g. `--- INPUT ---` / `--- END INPUT ---`). Never bury input inside instructions.
4. **Constraints:** format, length, language, tone, and what NOT to do — each as its own line. Bengali script for study/exam work; English otherwise unless the user says otherwise.
5. **Output:** the exact shape — headings, numbering, JSON keys, word/line counts.
6. **Self-check:** one instruction to verify before answering (see pattern 4).

Cut every word that does not change the output. If removing a sentence would not change the answer, remove it.

### 3. Show before / after

Present both in full, then a change list: one line per change, each naming the pattern and the failure it fixes. Example format:

- `[Pattern 1] Added role "HSC Chemistry examiner" — fixes drift (was: no role).`
- `[Pattern 5] Output now: 5 numbered questions + separate answer key — fixes wrong format.`

### 4. Hand off the testable artefacts

Your return must include: the rewritten prompt (verbatim, copy-paste ready), the patterns applied (with the table row they came from), and any example inputs the test phase will need.

## Return contract

Return exactly this, nothing else:

- **original:** the prompt verbatim.
- **rewritten:** the new prompt verbatim, copy-paste ready.
- **patterns_applied:** 1–3 patterns, each with the failure-mode row it came from.
- **changes:** one line per change (pattern + what + why).
- **deferred:** patterns held for a later iteration, or "none".
- **test_inputs:** 2–3 sample inputs the test phase can use, or "use the diagnose pass bar inputs".

## Rules

- Never add a pattern the failure mode does not call for. "More patterns" is not "better prompt" — pattern 6 exists to stop exactly that.
- Keep the user's voice: plain language, no jargon without a one-line explanation, Bengali for exam work.
- No secrets in the rewrite. If the original prompt contained a token or password, drop it and flag it.
- The rewrite must work in the target tool named in the diagnose return (Muse chat, Claude, Gemini in AI Studio). If it needs a feature that tool lacks (e.g. JSON mode in plain chat), say so and adapt the output shape to plain text.
