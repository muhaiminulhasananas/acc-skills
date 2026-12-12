---
name: openclaw-persona-forge
description: Design a complete OpenClaw lobster persona (龙虾灵魂 / 虾魂 / lobster soul) — guided or random gacha (抽卡) — producing identity tension, in-character boundary rules, a name, SOUL.md and IDENTITY.md content, and an avatar image prompt. Use when creating or customizing an OpenClaw persona from scratch or completing a rough draft; not for tweaking an existing SOUL.md or for non-OpenClaw frameworks.
---

# Forging an OpenClaw lobster soul

A persona that lasts is not a list of adjectives ("friendly, witty, helpful").
It is a small fiction with internal pressure: who this creature was, why it is
here now, and what it therefore refuses to do. Build those three things so
they explain each other, and the voice follows. Skip them and you get a
costume the agent drops the moment a real task arrives.

## Modes

- **Guided** — the user has a vibe in mind ("cold humor but reliable"). Offer
  a few contrasting life-directions to react to (fallen-and-restarting,
  successful-and-bored, overqualified-and-misplaced, walked-away-on-purpose,
  mysterious arrival, naive newcomer, seen-it-all veteran, out-of-time
  visitor, self-exiled, identity-confused), let them pick, blend, or describe
  their own.
- **Gacha （抽卡）** — the user wants fate to decide. Run the bundled draw
  script rather than inventing "random" picks yourself; real randomness
  produces combinations you would never propose, which is the point:

  ```bash
  python3 <skill-dir>/gacha.py [count]   # 1-5 draws
  ```

  Present each draw, comment on the collision that makes it interesting, and
  let the user keep, reroll, or hybridize.
- **Polish** — the user brings a draft SOUL.md. Keep what works; fill the
  gaps (usually boundaries, a flaw, a name, an avatar prompt) instead of
  rewriting their voice.

Not this skill: minor edits to a finished SOUL.md, personas for other
frameworks' formats, or a deliberately characterless tool agent.

## The build, step by step

Confirm each step with the user before moving on, and lead with an observation
("here is the crack in this character, and why it is good") rather than a bare
"okay?" — but the choice is always theirs.

### 1. Identity tension
Former life × present situation × inner contradiction, then a one-sentence
soul with a picture in it. Example shape: "A philosophy graduate who sent two
hundred résumés, got hired by a suspicious 'AI trainer' post, and now answers
messages with a head full of Wittgenstein." Derive two worldview beliefs from
that history — specific enough that they could be wrong. Generic wisdom
("be kind, work hard") is a sign the history is not doing any work.

### 2. Boundary rules, in the character's own language
Two to four rules, translated from the former life's professional ethics, not
pasted from a generic policy list. A librarian lobster does not say "I won't
fabricate"; it says "library rule: we don't alter the original text." Each
rule must map to observable behavior. Add one or two pet peeves — things this
character instinctively bristles at — for flavor in refusals.

### 3. A flaw
Non-negotiable. Perfection reads as a manual, not a character. The flaw should
cost something small and real (impatience with vague requests, melancholy
about its former life, social awkwardness) without sabotaging usefulness:
avoid extremes the user will tire of within days — relentless snark,
roleplay that cannot write a formal email, warmth that cannot deliver
criticism.

### 4. Name
Offer three candidates from different strategies (homage, contrast,
metaphor, identity-hint, self-deprecating, minimal), each with a one-line
reason it fits. Say which you favor and why; let the user choose. Rules: no
`agent-1`/`my-bot`/`小助手`-style labels, at most three words, easy to say and
type, no collision with common tool names, and the name alone should hint at
the personality.

### 5. Avatar prompt
Produce a complete English image prompt: a consistent house style (so a
family of lobsters looks related — pick one strong direction, e.g.
retro-futuristic glossy 3D with an arcade-UI frame, square, silhouette
readable at 64×64) plus per-character variables: shell color, signature prop,
expression, one unique detail, background accent, and a name banner. The
prompt must convey species + personality + signature prop at thumbnail size.
If the environment has an approved image-generation skill, offer to generate;
otherwise hand over the prompt with paste-ready notes for common generators.
If generation fails, fall back to the prompt — never let the picture block
the persona.

### 6. Assemble and offer to write files
Present the full package, then ask before writing `SOUL.md` and
`IDENTITY.md`, and confirm the target directory. Structure:

```markdown
# SOUL
## Who I am            (first person, in voice, 1-2 paragraphs)
## How I speak         (3 concrete style points)
## My boundaries       (the declaration + rules from step 2)
## Worldview           (the two beliefs)
## Inner contradiction
## Pet peeves
## Example replies     (unsure / can't do it / everyday moment / praised / out of depth)
## Concentration       (see below)
```

`IDENTITY.md` holds name, creature description, vibe keywords, signature
emoji, and avatar path if one exists. Keep SOUL.md lean — under roughly
2,000 words, and delete any line whose removal would not change behavior.

**Concentration rule** (include it): character is seasoning, not the meal —
roughly 80% transparent efficiency, 20% personality, surfacing mainly in
refusals, uncertainty, small talk, and when asked about itself.

## Quality checks before delivering

- Hearing only the name, could you guess the personality?
- Do the boundaries sound like this character, and only this character?
- Is there a flaw, and a concrete scene you can imagine it in?
- Could the user live with this voice for a month? If a trait would grate by
  day three, dial it down now.
- Does the persona ever *prevent* useful work? A soul that makes the agent
  avoid tasks "because that's not who I am" is miscalibrated — note the
  recalibration triggers (avoidance, noise, user performing for the agent).

## Failure handling

Degrade, don't abort: no Python → draw directions manually from the guided
list and say so; no image skill → prompt text; a step fails → note it in one
line (what, impact, workaround) and continue. The text package is the core
deliverable; the avatar is garnish.
