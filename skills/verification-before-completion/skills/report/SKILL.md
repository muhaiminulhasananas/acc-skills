---
name: report
description: "Phase 3 of verification-before-completion: write the completion report that separates verified claims from failed and unverified ones, scan for red-flag language, and state what was not checked. Use after the run-verify phase has adjudicated every claim."
---

# Report — Phase 3 of Verification Before Completion

Write the completion report. The report is the only form in which a
completion claim may be made: verified claims with their evidence quoted,
failed claims with their actual status, unverified claims named and not
claimed anywhere else. If the message opens with satisfaction while the
Failed or Unverified sections are non-empty, the report is wrong.

## Input

- The run-verify phase's return: VERIFIED / FAILED / UNVERIFIED lists and
  the evidence log.
- The draft completion message the worker was about to send.

## Steps

1. **Build the report** in the exact format from the main skill:
   - **Verified** — one line per claim, with the proof command and the
     quoted output (exit code, counts).
   - **Failed** — one line per claim, with the proof output and the actual
     status. Never soften, never omit.
   - **Unverified (do NOT claim these)** — one line per claim, with the
     blocker or the uncovered part.
   - **Not checked** — anything in scope that no proof command covered.
2. **Scan the draft message for red-flag language.** Quote every instance:
   "should", "probably", "seems to", "looks like", "I think it's done",
   satisfaction before evidence ("Great!", "Perfect!", "Done!", "All
   good!"), and any wording implying success for a claim that sits in
   Failed or Unverified. Rewrite each flagged line so it states only what
   the evidence supports.
3. **Check the opening.** If Failed or Unverified is non-empty, the report
   must not open with satisfaction. Lead with the actual status (e.g.
   "2 of 4 checks pass; 1 failed, 1 could not run"). If everything is
   Verified, the opening may state completion — with the evidence attached.
4. **Check the language rule.** The report uses the user's language for
   the work itself (Bengali for study/exam work such as HSC Chemistry
   packs); the section headings and the Verified/Failed/Unverified split
   stay as in the main skill's format so the split is always visible.
5. **Hand back the final message.** The report plus the corrected wording,
   ready to send. Nothing in it claims an unverified item.

## Return schema

```markdown
## Completion report — <task>

### Verified
- <claim> — <proof command> → <output quoted: exit code, counts> ✓

### Failed
- <claim> — <proof command> → <actual output> ✗ — <actual status>

### Unverified (do NOT claim these)
- <claim> — <why it could not be verified / what is blocking it>

### Not checked
- <anything in scope that no proof command covered>

### Red-flag language fixed
- "<original wording>" → "<corrected wording>"

### Final message (ready to send)
<the corrected completion message, in the user's language>
```

## Rules

- A claim in Unverified must not appear as a success anywhere in the
  final message — not in the opening, not in a summary, not implied.
- A claim in Failed must appear with its actual status, not as "almost
  done" or "mostly working".
- If every claim is Verified, say so plainly and keep the evidence quoted
  — the evidence is what makes the claim, not the word "done".
- If a proof command printed a secret, the report quotes only exit codes
  and counts for that command.
- Do not re-run proof commands in this phase. If the evidence log is
  missing a claim, send it back to run-verify — do not fill the gap with
  wording.
