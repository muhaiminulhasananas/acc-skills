---
name: brand-guidelines-identity
description: Use when starting a brand sheet, when the brand has no agreed identity yet, or when logo usage needs rules — Phase 1 of brand-guidelines: define the brand core (name, what it does, who it is for, values, personality) and the logo rules (variants, clear space, minimum sizes, don'ts). Do NOT use to decide market positioning (use marketingskills positioning) or to generate a logo image (out of scope).
---

# Identity (Brand Guidelines, Phase 1)

Define who the brand is and how its logo may be used. Everything later — color, type, voice, audit — reads this section first.

## Inputs

- The product or startup: what it does, in one sentence, from the user.
- The audience and the positioning doc, if marketingskills `positioning` already exists — read it, do not re-decide it.
- Any existing logo file, name spelling, or tagline the user already has. Missing assets are flagged `[NEED: ...]`, never invented.

## Steps

1. **Pin the core in one block.** Name (exact spelling, fixed once), one-sentence description, audience, three values (each one verb, not an adjective — "deliver in 10 minutes", not "fast"), and three personality traits (each with its opposite — "playful, not silly" — so the trait has an edge).
2. **Fix the name rules.** Exact spelling and capitalisation, how it appears in sentences, in file names, and in a domain or handle. If the name has a Bengali form, fix that spelling too and say which form is used where.
3. **Write the logo rules.** For each logo variant the user has (primary, monochrome, icon-only): where it is used, minimum width in px, clear space (measured in the logo's own height — e.g. "one cap-height on all sides"), and what background it may sit on. If a variant does not exist, write `[NEED: <variant>]` and move on.
4. **Write the logo don'ts.** At least five, each concrete: never stretch, never recolor, never add effects, never place on a busy photo without a solid backing, never set smaller than the minimum. Each don't names the violation, not a vague warning.
5. **Write the section into `brand-sheet.md`.** Section 1, Identity, plus the logo rules and don'ts. If the section already exists, change only what the task asks to change and say what changed.

## Return contract

Return to the coordinator:

- `identity:` the core block (name, sentence, audience, 3 values, 3 traits with opposites).
- `logo_rules:` variants with minimum sizes, clear space, and allowed backgrounds; `[NEED: ...]` for missing variants.
- `donts:` the five or more logo don'ts.
- `sheet_updated:` the path to `brand-sheet.md` and which lines changed.

## Rules

- A value that could describe any company is not a value — rewrite it until it could only describe this brand.
- Never invent a tagline, a logo, or a name variant. If the user has none, the section says so and flags `[NEED: ...]`.
- Do not decide positioning here. If no positioning doc exists and the task needs one, say so and stop — the coordinator routes that to marketingskills first.
