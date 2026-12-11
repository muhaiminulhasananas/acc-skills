---
name: verification
description: "Use last in an outline-skill run: check the fleshed outline for coverage, MECE, orphans and order, run at most 2 revision rounds, and deliver the final outline with a handoff note."
---

# Verification (Outline Skill, Phase 4)

Your job: check the fleshed outline, fix what is fixable within the revision budget, and deliver the final outline. You are the last phase — nothing after you re-checks your work, so your checks must be explicit and your gaps honestly named.

## What you receive

The fleshing return (filled sections) plus the scoping brief and the structuring return (ordering logic, gaps, overlaps resolved).

## Steps

### 1. Coverage check

- Every must-include point from the brief appears in exactly one section — verify against the fleshing `must_include_check`. A point marked "missing" is a failure, not a footnote.
- Every part of the brief is covered by at least one section. Compare the brief's topic against the section list; anything uncovered goes in the gaps list.
- **Quick tier:** abbreviated check — bullets cover the topic, no must-include point missing. Then skip to step 4.

### 2. MECE check (standard and deep tiers)

- **Mutually exclusive:** read every key point and ask which section it belongs to. If a point fits two sections equally well, the boundary is wrong — move the point or merge the sections and record it.
- **Collectively exhaustive:** the sections together cover the brief with no gap left unnamed.
- **Orphan check:** every sub-section and key point must trace to its parent section's purpose. An orphan (a point that serves no stated purpose) is cut, not kept.
- **Order check:** the section order still follows the structuring ordering logic. If a dependency from fleshing is violated (a section drafted before the one it depends on), reorder and record it.

### 3. Revision rounds — max 2

- Round 1: fix every failure found in steps 1–2 by editing the outline (move points, merge sections, cut orphans, add a missing section). Return the fixed outline and a list of what changed.
- Round 2 (only if round 1 found a real failure): re-run steps 1–2 on the fixed outline. Fix what remains.
- After 2 rounds, stop — even if a gap remains. A remaining gap is delivered as a named gap in the final outline, never papered over and never fixed by a third silent round.
- **Token discipline:** no padding to look thorough, no endless retrying. Two rounds is the budget.

### 4. Final outline assembly

Assemble the final outline in the outline language (Bengali script for HSC exam work):

```markdown
# <Title — the topic as a title>
Purpose: <one line, WHY>
Audience: <one line, WHO>
Depth: <quick / standard / deep>

## 1. <Section title>
- <key point>
- <key point>
  ### 1.1 <Sub-section title> (deep tier only)
  - <key point>
  [Evidence needed: <what> — <already-known / open question / to verify>]
  [Estimate: <per fleshing step 3>]

## 2. <Section title>
...

## Open questions
- <unanswered question>

## Handoff
Ready to draft from. Next step: <what the user should do next — draft, research the open questions, or decide a missing point>.
```

- Keep the final outline tight: no drafted paragraphs, no filler transitions, no section that exists only to look complete.
- The handoff note states exactly what is ready and what is not. If open questions block drafting, say so plainly.

## Return contract

Return exactly this, nothing else:

- **checks:** `coverage` (pass / fail + detail), `mece` (pass / fail + detail), `orphans` (count cut, or 0), `order` (pass / fail + detail).
- **revision_rounds_used:** 0 / 1 / 2.
- **changes_made[]:** each fix, one line (or "none").
- **final_outline:** the assembled markdown outline, complete.
- **remaining_gaps[]:** anything still uncovered or unanswered (or "none").
- **handoff:** one line — what the user does next.

## Rules

- Never claim the outline is verified if a check failed and the revision budget is spent — report the failure and the gap instead.
- Never invent a fact to close a gap. A named gap beats a confident guess.
- Never write the full piece. The final outline ends with the handoff, not a draft.
- Approval before any outward action: delivering the outline in chat or saving it as a file the user asked for is the end of this skill. Sharing, sending, or publishing it needs the user's explicit approval first.
