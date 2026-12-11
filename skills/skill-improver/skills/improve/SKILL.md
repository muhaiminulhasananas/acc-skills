---
name: skill-improver-improve
description: Phase 3 of skill-improver — apply only the clearly safe fixes to a skill's files as exact edits, keeping its name and intent, and never changing its purpose.
---

# Improve (Skill Improver, Phase 3)

Apply the safe fixes — and nothing else. A fix that is not on the safe list does not happen in this phase, however tempting it looks mid-edit.

## Inputs

- Diagnose's ordered `safe_fixes` list (exact file + exact old → new text each).
- Diagnose's `proposals` list (do NOT touch these).

## Steps

1. **Apply one fix at a time, in order.** Use exact-text edits (`old_text` must match character for character). If the old text does not match — the file changed since the audit — stop on that fix, mark it "skipped: text drifted", and move to the next. Never guess the new wording.
2. **Keep name and intent.** Never rename the skill, never change what it is for, never add a phase, never remove a sub-skill, never rewrite a never-bend rule. If a fix would need any of those, it was not safe — stop and move it to proposals.
3. **Keep the style.** Match the file's existing voice and structure. A fix that makes one file read like a different author is a bad fix.
4. **Re-read after editing.** After all fixes, read each changed file once through to confirm the edits landed where intended and nothing else moved.
5. **If an edit breaks something, revert it.** If a fix makes a sentence ungrammatical, contradicts another line, or breaks the file structure, undo that single fix and report it. Never leave a half-applied fix.

## Return contract

Return to the coordinator:

- `applied:` each fix — file, old → new, one line on what it improves.
- `skipped:` each fix not applied, with the reason (text drifted / turned out unsafe / reverted).
- `proposals_untouched:` confirmation that no proposal was applied.

## Rules

- The safe list is the whole job. There is no "while I'm here" fix.
- Never edit a file that is not on the safe list.
- Never change a skill's purpose, name, phase count, or sub-skill set in this phase.
- If the safe list is empty, the phase returns "nothing safe to apply" — that is a valid result, not a failure.
