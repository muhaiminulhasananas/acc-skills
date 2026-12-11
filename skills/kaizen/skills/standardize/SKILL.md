---
name: kaizen-standardize
description: "Use after a kaizen change has been verified KEPT: write the winning version down as the standard, delete the old way, and log the cycle so it is never re-debated. Do NOT use for a REVERTED change — that goes in the log only, with no standard change."
---

# Standardize (Kaizen, Phase 4)

Your job: make the kept improvement permanent and visible. You update the standard, delete the old way, and log the cycle.

## What you receive

The baseline, improve, and verify returns — including the verdict (KEPT or REVERTED) and the before → after numbers.

## Steps

### 1. If the verdict is REVERTED — log only

- Append the log entry (step 3) with verdict REVERTED. Change no standard, no template, no skill file.
- Confirm the phase-2 revert held (read the file). If it did not hold, fix that first — a half-reverted change is worse than no change.
- Return the log entry. You are done.

### 2. If the verdict is KEPT — update the standard

- Write the winning version into the workflow's real home: the skill file, the briefing template, the pack template, or the checklist — wherever the next run will actually read it.
- Delete the old way. Do not keep the old version alongside the new one as a fallback — two versions side by side guarantee drift. The log entry is the record of what the old way was.
- Keep the update minimal: the one changed step, in the existing format. Do not rewrite the whole document around it.

### 3. Append the log entry

Append one entry to the workflow's `improvements.md` (for a skill, `<skill>/improvements.md`; for a recurring task, `~/workspace/<task>/improvements.md`; create the file if it does not exist):

```
## YYYY-MM-DD — <one-line change>
- Baseline: <numbers, before, with source>
- Change: <exactly what changed, one thing>
- After: <numbers, after, with run count>
- Verdict: KEPT / REVERTED — <one line of evidence>
```

### 4. Check for overlap before finishing

- Run `muse.skill_search` with 2–3 phrasings for the workflow's job. If another skill now promises the same step, note it in your return — do not silently duplicate it, and do not rewrite the other skill in this phase.

## Return contract

Return exactly this, nothing else:

- **standard_updated:** the file changed and what now reads differently (or "none — verdict was REVERTED").
- **old_way_deleted:** yes / no, with the location (or "n/a — REVERTED").
- **log_entry:** the appended entry, verbatim.
- **overlap:** any other skill promising the same job, or "none found".
- **next_candidate:** the most promising wasteful step for the next cycle (from the baseline's list), or "none".

## Rules

- One cycle, one log entry. Never batch several cycles into one entry.
- Never edit MEMORY.md, never connect an app, never send anything outward in this phase.
- The standard is what the next run reads. If the update lives only in chat, it did not happen.
