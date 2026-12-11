---
name: writing-skills-intent
description: "Use when starting a new skill or redefining an existing one's purpose — before a single line of SKILL.md is written, capture what the skill must enable, when it triggers and when it must not, and what its output looks like. Phase 1 of writing-skills: ask the four intent questions, probe edge cases, draw the negative boundary, and decide whether a skill is justified at all. Do NOT use for writing the prose (phase 3) or reviewing a finished draft (phase 4)."
---

# Intent (Writing Skills, Phase 1)

No line of SKILL.md gets written until the intent is nailed down. A skill written before its intent is clear is a skill that undertriggers, overtriggers, or does the wrong job politely.

## Inputs

- The user's request, in their own words.
- The current conversation: it may already contain a workflow the user wants captured ("turn this into a skill"). Extract answers from history first — the tools used, the sequence of steps, corrections the user made, input/output formats observed.
- The live inventory: `~/.claude/skills/` on disk + `muse.skill_search`. A skill that duplicates an existing one is a routing problem, not a new skill.

## Steps

1. **Fill the four intent questions from conversation history first** (the tools used, the sequence of steps, corrections the user made, input/output formats observed):
   1. What should this skill enable the agent to do?
   2. When should it trigger? (What user phrases, contexts, file types, or situations.)
   3. What is the expected output format? (File, report, chat answer, artifact — and its shape.)
   4. What does success look like? (One sentence the user would agree with.)
2. **Ask the user only for the gaps.**
3. **Get the user's confirmation of the intent before moving on.**
4. **Probe edge cases**: input/output formats, example files, success criteria, dependencies, breaking inputs, and what the skill should refuse.
5. **Draw the negative boundary.** Name the adjacent jobs it must NOT take: the neighbouring skill that owns them, the one-off task that needs no skill, the work that belongs to another phase. Write the boundary as a sentence, not a feeling.
6. **Search the inventory for a skill that already promises this job.** If one exists, the answer is usually to improve or split it (hand to skill-improver), not to write a second one.
7. **Decide: skill or not.** A skill is justified when the work repeats, is multi-step, carries domain knowledge, or has a quality bar a plain prompt keeps missing. A one-off with only a small gain gets done directly — no skill is written.

## Return contract

Return to the coordinator:

- `intent:` one sentence — what the skill enables.
- `triggers:` 3–6 concrete user phrases or contexts that must trigger it.
- `non_triggers:` 2–4 near-misses that must NOT trigger it (adjacent skills, one-offs).
- `output:` the expected output format, with its shape.
- `success:` the one-sentence success test.
- `existing_skill:` the closest existing skill, or "none", with the reason a new skill is still justified.
- `proceed:` yes/no — whether a skill is worth writing at all.

## Rules

- Never invent a trigger phrase the user would not actually say. Triggers come from the user's words, not from the skill author's imagination.
- Never skip the negative boundary. A skill with no stated non-triggers will overtrigger.
- Never proceed to drafting on an unconfirmed intent — the user's confirmation is the gate.
