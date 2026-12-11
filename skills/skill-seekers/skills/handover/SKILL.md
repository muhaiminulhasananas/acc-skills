---
name: handover
description: Phase 5 of skill-seekers — report the pick, the score, and the validation result in one line each, and hand the task to the skill that will run it.
---

# Hand over (Skill Seekers, Phase 5)

Your job: close the run with a short report the user can act on. You build nothing and re-score nothing. You return the final word on this seek.

## What you receive

The adopt phase's return: the decision, the skill name and path (or "none built"), the source, the validation output, the audit before → after score, the discoverability ranks, and the conflict fixes applied — plus the original task.

## Steps

### 1. Write the report — one line each

- **Pick:** the skill name, what it does, and the decision (ADOPT / USE-LOCAL / BUILD-FROM-SCRATCH / DEFER).
- **Score:** the winner's total out of 30 and the deciding criterion, or the reason no candidate survived.
- **Validation:** the validator's exact output, or "not built" with the reason.
- **Next step:** what runs the task now — the adopted skill's name, the local skill to load, the direct work to do for a DEFER, or the PENDING RE-RESEARCH note with the exact calls tried when the original stayed unreadable.

### 2. Say what was not checked

- Name every candidate file the evaluate phase marked unread, every dependency gap recorded, and every tie the compare phase left open. A report that hides its gaps overstates its pick.

### 3. Hand the task onward

- If the decision was ADOPT or BUILD-FROM-SCRATCH, name the skill to load for the task and stop: running the task belongs to the caller (usually skill-router), not to this phase.
- If the decision was USE-LOCAL, name the local skill to load.
- If the decision was DEFER, say what happens instead in one sentence — direct work with the tools at hand, or waiting on the user to close the dependency gap — and stop.

## Return contract

Return exactly this, nothing else:

- **pick:** one line.
- **score:** one line.
- **validation:** one line.
- **next_step:** one line.
- **not_checked:** the gaps, or "none".
- **files:** the path of the adopted skill, or "none".

## Rules

- Report in the user's language — Bengali script in chat for the user. Keep it to the six lines above; the user sees the pick, not the plumbing.
- Never restate the rejected candidates' scores unless asked. Never claim a skill is validated without the validator output from the adopt phase in front of you.
- Never present a DEFER as a pick. A defer is a checked dead end, and it is reported as one.
- Never send an email, message, or post, and never connect an app, as part of handing over.
