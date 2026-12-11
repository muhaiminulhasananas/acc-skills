---
name: kaizen-improve
description: "Use when a kaizen baseline has picked one target step: design and apply exactly one small change to that step and nothing else. Do NOT use without a baseline, and never bundle two changes into one cycle."
---

# Improve (Kaizen, Phase 2)

Your job: change exactly ONE thing about the target step, and leave everything else untouched. You return what changed and what did not.

## What you receive

The baseline return: workflow, baseline numbers, the ONE target step, and the already-tried list.

## Steps

### 1. Design the smallest change that could fix the target

- The change must attack the measured waste directly (repeated stories → a seen-list; drifting format → a fixed template; repeated validation failures → a checklist run earlier).
- Smallest viable version first: a list, a template, a checklist, a reordering — not a rebuild, not a new tool, not a new agent.
- Check the already-tried list: if this exact change was REVERTED before, stop and say so — do not re-apply it unless the baseline proves the situation changed.
- Token check: the change must not add steps, agents, words, or tokens unless the baseline shows the added cost is smaller than the waste it removes. If it pads work, pick a smaller change.

### 2. Apply it — and only it

- Edit the one file, template, or checklist the target step lives in. Use `muse.edit` for a surgical change; do not rewrite the whole file.
- Do not touch any other step, any other file, or any "while I'm here" fix. A second fix, however small, voids the cycle — the verify phase could not tell which change did what.
- If applying the change requires an outward action (sending, posting, deploying, connecting an app), STOP and hand back: that needs the user's explicit approval, which this phase does not have.

### 3. Record the change

- Write the change down in one paragraph: what was different before, what is different now, and which file changed. This text goes to the verify phase verbatim.

## Return contract

Return exactly this, nothing else:

- **change:** one paragraph — before vs after, and the file(s) changed.
- **target:** the step it attacks, and the baseline number it should move.
- **untouched:** the steps and files you deliberately did not change.
- **expected_effect:** which baseline number should move, and in which direction (e.g. "repeated stories 2 → 0").
- **blocked:** anything you stopped on (e.g. needs user approval for an outward action), or "none".

## Rules

- Exactly one change. If you catch yourself making a second one, revert the second one on the spot.
- Never claim the change worked — that is phase 3's verdict, from measured numbers.
- No passwords, tokens, or secrets in any file you touch.
- Prefer deletion over addition: removing a redundant step is a better change than adding a new check.
