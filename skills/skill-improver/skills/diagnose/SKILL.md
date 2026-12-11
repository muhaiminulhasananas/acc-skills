---
name: skill-improver-diagnose
description: Phase 2 of skill-improver — rank audit findings by impact on output quality (P0/P1/P2), label the skill keep/fix/split/compress/rebuild, and split safe fixes from proposals.
---

# Diagnose (Skill Improver, Phase 2)

Turn findings into a ranked plan. Impact on output quality is the only ranking axis — not how easy the fix is, not how loud the finding sounds.

## Inputs

- Audit's findings, score, overlap list, discoverability ranks, stale lines.

## Steps

1. **Rank every finding by impact:**
   - **P0 — output is wrong or the skill cannot be used.** Broken references, a phase with no file, a rule that contradicts another rule, a missing guardrail that lets the skill do the wrong thing, a description so thin the skill never triggers. Fix first.
   - **P1 — output is weaker than it should be.** Vague steps, missing return contract, missing examples, discoverability rank below top 3, duplicated work with another skill, stale lines. Fix next.
   - **P2 — polish.** Wording tightens, an extra example, a clearer heading, token savings. Fix only after P0/P1, or not at all.
2. **Label the skill** (from the hqhq1025 recommendation labels):
   - `keep` — healthy; only P2 items at most.
   - `fix` — P0/P1 items exist; the skill is worth repairing in place.
   - `split` — one skill contains two unrelated jobs; each half would be clearer alone.
   - `compress` — the skill is too large for its value; move detail to references or merge phases.
   - `rebuild` — the purpose is right but the structure is broken beyond repair, or the purpose itself is wrong. Do NOT rebuild here — hand it to skill-creator's rules and say so.
3. **Split safe fixes from proposals.** A fix is SAFE only when it cannot change what the skill does:
   - Safe: frontmatter keyword/description improvements, typo and stale-count fixes, adding a missing return contract line, tightening a vague word into a concrete rule, adding an example.
   - Proposal (do NOT apply): anything that changes behaviour, scope, phase order, a never-bend rule, or a user decision; anything that merges/splits a skill; anything that removes a sub-skill.
4. **Order the safe fixes.** Highest impact first; a fix that unblocks another fix goes first.

## Return contract

Return to the coordinator:

- `label:` keep / fix / split / compress / rebuild, with one line of reasoning.
- `p0:` the list, each with its quoted evidence.
- `p1:` the list, each with its quoted evidence.
- `p2:` the list, each with its quoted evidence.
- `safe_fixes:` the ordered list of fixes to apply, each with the exact file and the exact old → new text.
- `proposals:` the list of changes NOT to apply, each with one line on why it is a proposal and what decision it needs.

## Rules

- Impact is judged by output, not effort. A one-word fix that makes a skill trigger is P0; a full rewrite that only polishes prose is P2.
- If a finding has no quote, it does not enter the ranking — send it back to audit.
- A `rebuild` label stops the improve phase. Report it and stop.
- Never rank by popularity or stars. A famous skill with a vague step is still a P1.
