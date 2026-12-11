---
name: brand-guidelines-voice
description: Use when a brand sheet needs its voice and tone guide, or when copy across channels sounds inconsistent — Phase 3 of brand-guidelines: define how the brand sounds: personality traits in words, tone by channel, do and don't word lists, and language rules, with sample lines that prove the voice. Do NOT use to write campaign or page copy itself (use marketingskills copywriting or frontend-design copy) or to decide market positioning (use marketingskills positioning).
---

# Voice (Brand Guidelines, Phase 3)

Define how the brand sounds. Copywriters — human or skill — read this section and sound like the brand; they never improvise a voice.

## Inputs

- The identity section of `brand-sheet.md` (the personality traits with opposites — the voice must match them, not contradict them).
- The languages the brand actually uses. For a Bangladeshi brand this usually means Bengali and English — fix which language is used where, and never assume English-only.

## Steps

1. **Turn each personality trait into a writing rule.** "Playful, not silly" becomes: jokes are allowed about the product, never about the customer; one joke per message at most. Each trait gets one concrete rule.
2. **Set the tone by channel.** App UI, marketing post, support reply, and formal notice (invoice, terms, bank letter) — one tone line each, with what changes between them. A support reply and a marketing post must not sound identical.
3. **Write the word lists.** Ten words the brand uses (its own vocabulary — product names, the words customers use) and ten words it never uses (jargon, superlatives it cannot prove, competitor names as insults). Each banned word names its replacement.
4. **Fix the language rules.** Which language for the app, for marketing, for support. If Bengali is used, fix the register — formal আপনি or familiar তুমি — and use it identically everywhere. Mixed registers in one brand are a violation.
5. **Write three sample lines.** One app UI string, one marketing line, one support reply — each proving the voice, each in the language that channel actually uses. A sample that could belong to any brand is rewritten.
6. **Write the section into `brand-sheet.md`.** Section 4, Voice, with traits, channel tones, word lists, language rules, and samples.

## Return contract

Return to the coordinator:

- `voice_rules:` one writing rule per personality trait.
- `channel_tones:` tone line per channel (app UI, marketing, support, formal).
- `word_lists:` ten do-use words, ten never-use words with replacements.
- `language_rules:` language per channel and the fixed register.
- `samples:` the three sample lines.
- `sheet_updated:` the path to `brand-sheet.md` and which lines changed.

## Rules

- Never invent claims the brand cannot prove — no superlatives, no invented numbers, no invented customer quotes in the samples.
- The voice must match the identity traits. A trait that says "plain-spoken" and a voice full of jargon is a contradiction — fix the voice, not the trait.
- Do not write campaign or page copy here. Samples prove the voice; the real copy is written by marketingskills or frontend-design reading this section.
