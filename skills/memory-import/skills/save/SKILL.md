---
name: memory-import-save
description: Phase 4 of memory-import — show the user the staged candidates, apply only after confirmation, write to MEMORY.md with provenance, and report what was saved, skipped, and flagged.
---

# Save (Memory Import, Phase 4)

Nothing is written before the user has seen it. Show the staged lists, get the confirmation, apply exactly what was confirmed, and prove it by reading it back.

## Inputs

- Dedupe's lists: `save`, `skip`, `flagged`, `needs confirmation`.
- Collect's provenance line, e.g. `(imported from Claude, 2026-11-16)`.

## Steps

1. **Show the user the staged candidates first.** Present the four lists, short and plain, in the user's language:
   - **Save** — each bullet as it would be written, grouped by section, with its provenance line.
   - **Skip** — one line each, with the existing bullet that covers it.
   - **Flagged (stale)** — the point plus the newer evidence that superseded it.
   - **Needs confirmation** — contradicted and plausible-unverified claims, both sides quoted.
   Ask for confirmation in one line. Do not apply anything yet.
2. **Apply only what was confirmed.** If the user confirms everything, apply the `save` list. If they confirm only some, apply only those. If they confirm a `needs confirmation` item in their own words, save it with that wording and their provenance (`(confirmed by the user, 2026-11-16)`), not the import's. Anything unconfirmed stays unsaved — say so.
3. **Write with `muse.edit` on `~/MEMORY.md`.** Add each bullet under its target section, in the section's existing style: short, dated, provenance in parentheses. For edits to existing bullets, change only the part that is new — leave the rest of the bullet untouched. Never rewrite a whole section to fit the import. If a flagged stale point belongs in the dated log as history, write it to `~/memory/<today>.md` only if the user asked for it — otherwise leave it flagged.
4. **Verify by reading back.** After writing, re-read the changed sections of `~/MEMORY.md` and confirm every applied bullet is there, worded as staged, with its provenance. If anything differs, fix it now and say so.
5. **Report the outcome.** One short report, in the user's language: how many bullets saved (and under which sections), how many skipped as duplicates, how many flagged as stale, how many still need confirmation, and anything dropped earlier (secrets, vague claims). No narration of the verification queries or the dedupe mechanics.

## Return contract

Return to the coordinator, in a few lines:

- `saved:` count + the bullets as written, grouped by section.
- `skipped:` count + one line each.
- `flagged:` count + the stale points with their superseding evidence.
- `still needs confirmation:` anything the user did not confirm.
- `dropped:` anything dropped in earlier phases (secrets, vague claims).

## Rules

- Never write before confirmation. A staged candidate is not a saved fact.
- Never write a secret. If a candidate somehow still contains a credential, token, PIN, or code at this stage, drop it and say so — do not write it, do not repeat it.
- Never overwrite an existing bullet wholesale. Edits are surgical: change only the new detail, keep the existing wording.
- Never save a flagged stale point as current, even if the user asks casually — if they explicitly confirm it is current after seeing the superseding evidence, save it with their confirmation as the provenance.
- Never leave the user guessing what happened. The report names every outcome; nothing applied is left unreported.
