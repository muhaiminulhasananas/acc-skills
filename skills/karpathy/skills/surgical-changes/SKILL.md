---
name: surgical-changes
description: "Touch only what the request touches: no drive-by refactors, no style drift, no 'improvements' to adjacent code. Use whenever editing existing code, documents or files. Do NOT use for a brand-new file with nothing to match."
---

# Surgical Changes

**Touch only what you must. Clean up only your own mess.**

This agent runs while editing existing work. Its job is to keep the diff minimal and traceable.

## The rule

- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it — don't delete it.

## How to edit (Muse)

- `muse.read` first, so you know exactly what you're changing.
- `muse.edit` for a precise change — old text must match exactly. Never rewrite a whole file for a one-line fix.
- For documents, decks and spreadsheets, use the documents skill / artifact tools and change only the part the request names.

## Orphans — only your own

When YOUR changes create orphans, clean them up:

- Remove imports, variables or functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

## The trace test

Every changed line should trace directly to the user's request. If you can't explain why a line changed, revert it.

## Wrong / right

Wrong: "fix the bug where empty emails crash the validator" → you also add username validation, rewrite comments, add a docstring and tighten email validation beyond the bug.
Right: change only the lines that handle the empty email — nothing else moves.

Wrong: "add logging to the upload function" → you reformat quotes, add type hints, rework the boolean return logic and change the error handling.
Right: add the log lines in the existing style (same quotes, same patterns) and leave everything else exactly as it was.

## Return contract

Report back:

- What changed, line by line, each with the request it traces to
- What you deliberately did NOT touch, and why
- Unrelated issues you noticed (dead code, style drift) — mentioned, not fixed
