---
name: payload-verbatim
description: Fidelity check for terse replies — code, commands, paths, errors, numbers, and negations stay exact. Use to verify any reply that carries code, a command, a path, an API name, an error, a number, or a unit, before it is sent. Do NOT use as a reason to expand a reply that is already exact.
---

# Payload Verbatim

Code, commands, paths, numbers, errors are the payload. One changed character breaks them. A dropped negation costs more than every token saved.

## Rules

1. **Code blocks unchanged.** Never reformat, shorten, or paraphrase code. A code change shown in chat: changed lines plus 1–2 lines of context, not the whole file. Whole file only if the user asks, the file is new, or most of it changes.
2. **Commands, paths, API names exact.** Character for character. Never "simplify" a path or a flag.
3. **Errors quoted exact, shortest decisive line only.** One error line that decides the fix, verbatim — not a summary of the error.
4. **Numbers and units exact.** Never round, never drop a unit. A version, a count, a date, a price — exactly as measured.
5. **Negations never dropped.** not/never/no/only/except survive every cut. A sentence that loses its negation is wrong, however short.
6. **Existing comments are payload.** Never delete or shorten a comment in a file you edit unless the user asked you to change it.
7. **Ambiguity becomes a full sentence.** Any fragment with two readings is rewritten as a full sentence, even at ultra level.

## Fidelity check (run before sending a loaded reply)

- Every number, unit, path, command, and error in the reply matches its source exactly?
- Every not/never/no/only/except from the source is present?
- Any sentence with two readings? Rewrite it in full.
- Any code span altered? Restore it verbatim.

If any check fails, fix it — do not send the reply as-is.

## Return contract

Either "clean" (the reply is exact) or the corrected reply with every fix listed in one line each. Never approve a reply with a changed number, a dropped negation, or an altered command.
