---
name: academy-guide-plan-path
description: Use when turning a learning goal into a sequenced path outline — audience, observable goal, prerequisites, modules in dependency order, and a time budget. Phase 2 of academy-guide. Do NOT use to write lessons — that is write-lesson — or to recommend an existing course.
---

# Plan Path (Academy Guide, Phase 2)

A path is a promise: after it, the learner can do something they could not do before. This phase writes that promise down and orders the work to keep it.

## Inputs

- The learning goal, in the user's words.
- The learner: who they are, what they already know, what language they learn in.
- The product or system, and the time budget the user gave (when none was given, ask once, then proceed with a half-day default).

## Steps

1. Write the goal as observable behaviour: "after this path the learner can ..." with verbs the learner can demonstrate.
2. List prerequisites: what the learner must already know or have (account, device, access).
3. Mark each prerequisite as confirmed or assumed. Verify an assumed prerequisite in lesson 1.
4. Break the goal into modules in dependency order. Each module names one outcome the learner can demonstrate.
5. Size each module: lesson count and minutes. Cap the whole path at the time budget the user gave; cut or defer the rest under "Later".
6. Write the outline into `learning-path.md` (in the workspace, next to the work it belongs to) with sections: Goal, Learner, Prerequisites, Modules (in order), Time, Later.

## Return contract

- The path outline in `learning-path.md`.
- A 3-line summary: module count and names, total time, first lesson.

## Rules

- No module without an observable outcome. A module that teaches "about" the topic without a demonstrable outcome is cut.
- Order by dependency, never by topic. A lesson that needs an earlier skill comes after it.
- Every module ends with a check (check-understanding owns the check).
- Never pad the path with a module the goal does not need.
- Keep the learner in view: the language, examples, and time budget fit the learner named in the inputs, not a generic learner.

## Example

**Input:** goal "a new ShopExample rider can take their first order alone"; learner: 3 riders, never used a delivery app; budget: one afternoon.

**Output:** 4 modules — account and first login (20 min); accepting an order (30 min); delivery and OTP (30 min); cash handling (20 min). Total about 1 hour 40 minutes, in Bengali. "Later": handling a cancelled order.
