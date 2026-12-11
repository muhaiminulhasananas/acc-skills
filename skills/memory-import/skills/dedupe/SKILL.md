---
name: memory-import-dedupe
description: Phase 3 of memory-import — compare verified claims with what is already saved, merge wording into existing sections, flag stale or superseded points instead of saving them as current, and return save / skip / needs-confirmation lists.
---

# Dedupe (Memory Import, Phase 3)

Verification said what is true. This phase says what is **new**. Memory is tight — the same fact saved twice is clutter, and a superseded fact saved as current is a lie the user will trip over later.

## Inputs

- Verify's verdicts: confirmed, plausible-unverified, contradicted (both sides quoted), stale, dropped.
- The current `~/MEMORY.md` (read it first, whole — it is the baseline) and the recent `~/memory/<date>.md` logs for anything dated.

## Steps

1. **Read the baseline first.** Read `~/MEMORY.md` in full and the recent daily logs. Note the section names (`## Facts`, `## Preferences`, …) and the writing style: short bullets, dated, provenance in parentheses. These are the sections new bullets must land in — prefer an existing section over a new one.
2. **Match each confirmed claim against the baseline.**
   - **Already saved, same meaning** → `skip`. One line: which existing bullet covers it. Do not reword what is already there.
   - **Already saved, but the import adds a detail** (a date, a number, a name) → `save` as an **edit to the existing bullet**, not a new bullet. Quote the existing bullet and the exact change.
   - **New, and a section fits** → `save` under that existing section, in the section's own style.
   - **New, and no section fits** → `save` under a short new section name only if the claim is genuinely a new category. One new bullet does not earn a new section — fold it into the closest existing one instead.
3. **Handle the flagged kinds.**
   - **Stale** → `flagged`, never `save`. Write the point with the newer evidence that superseded it, so the user can see why it was not saved as current. If it belongs in the dated log as history, say so — the save phase decides with the user.
   - **Contradicted** → `needs confirmation`. Present both sides exactly as verify quoted them. Do not pick a winner.
   - **Plausible-unverified** → `needs confirmation`, marked unverified. It may be saved only if the user confirms it in their own words.
4. **Merge wording, don't duplicate phrasing.** If the import says "the user prefers Vercel for deploying" and memory says "For website builds, prefers Vercel for deploying live / domains", that is one fact — keep memory's wording, add only what is genuinely new. Never save two bullets that say the same thing in different words.
5. **Keep the lists short and checkable.** Each entry is one line: the bullet as it would be saved (with its provenance line), or the reason it is skipped/flagged.

## Return contract

Return to the coordinator:

- `save:` the bullets to add or the exact edits to existing bullets, grouped by target section, each with its provenance line.
- `skip:` each skipped claim with the existing bullet that covers it.
- `flagged:` each stale point with the newer evidence that superseded it.
- `needs confirmation:` each contradicted or plausible-unverified claim, both sides quoted where there are two sides.

## Rules

- Never save a duplicate. If you are unsure whether a claim duplicates an existing bullet, it duplicates — put it in `skip` with the near-match quoted and let the user decide.
- Never save a stale point as current. "It was true in the import" is not a reason to write it into `~/MEMORY.md`.
- Never resolve a contradiction by picking the newer claim. Newer is not automatically truer — the import's date is the date it was pasted, not the date the fact was true.
- Never invent a new section for one bullet. A new section must earn its place with at least two bullets that fit nowhere else.
- Never reword existing memory to match the import's phrasing. The import adapts to memory's style, not the other way round.
