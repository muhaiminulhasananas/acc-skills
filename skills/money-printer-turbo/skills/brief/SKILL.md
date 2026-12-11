---
name: money-printer-turbo-brief
description: "Use when the money-printer-turbo pipeline needs its brief phase — turning a topic or keyword into a narration script, footage search terms, format decisions, and a claims ledger for one short video. Triggers inside the pipeline only, before any footage search or narration runs. Do NOT use for a script with no video attached (use writing-skills), for channel-level topic research across many videos (use youtube-automation phase 1), or for a script the user already wrote and approved (skip to phase 2 with the approved script as input)."
---

# Brief (money-printer-turbo phase 1)

Turn a topic into a script the camera can follow: narration text, search terms for footage, format decisions, and a ledger that traces every factual claim to a source. Output is a brief, never a video.

## Inputs

- The topic or keyword, in the user's words.
- The user's own script, when he wrote one (it replaces the generated script and still gets a claims ledger).
- Format choice: aspect (default 9:16), target length in seconds (default 30–45 s), language (Bengali for the user's ShopExample and study work).
- The user's own sources for the topic's facts (ShopExample plan, Chemistry chapter, notes file).

## Steps

1. Fix the format first: aspect, target length, language, and the one sentence the video must prove. Record them in `<run>/script.md` before writing a word of narration.
2. Write the narration script in the video language, in short spoken sentences, one idea per sentence. Target 130–150 spoken words per minute of narration; measure the real duration later in phase 3 and never trust the estimate.
3. Write the search terms: 5 short terms in English for stock search (stock libraries index English best), in script order when the footage must follow the story, plus the Bengali terms when the footage source is local.
4. Build the claims ledger in `<run>/claims.md`: one row per factual claim — claim text, source read in full, source location. A claim with no source is cut from the script in this phase, not flagged for later.
5. Write the title line: it promises only what the video delivers, in the video language, no clickbait, no power-word stuffing, no fabricated credibility line.
6. Write `<run>/terms.md` (the search terms with their script section each) and `<run>/script.md` (format, script, title). Return the run to the coordinator for phase 2.

## Composition

- writing-skills owns the script craft (hook, structure, plain language).
- verification-before-completion owns the verify-before-delivery discipline (no claim passes unverified).

## Return contract

- `script.md`: format (aspect, resolution, fps, target length, language), title, narration script split into sections with one idea each.
- `terms.md`: 5 search terms, each mapped to the script section it illustrates, in script order when footage must follow the story.
- `claims.md`: one row per factual claim (claim, source, location); every row sourced, or the claim is absent from the script.
- `status`: `ready` only when the script, terms, and ledger are all written; otherwise `blocked` with the exact missing piece named.

## Rules that never bend

- Never write a claim without a source read in full. A number with no source is cut.
- Never write clickbait, fake credibility lines, or placeholder links.
- Never estimate the narration duration and present it as measured. Phase 3 measures it.
- Never let the script exceed the target length by more than 20% — cut sentences, do not speed up the narration to fit.
- Never use the user's own script without a claims ledger for its facts.

## Example

Input: "Make a short about ordering medicine on ShopExample." Output: `script.md` (9:16, 30–45 s, Bengali; title "ফাস্টানোতে ওষুধ অর্ডার — দোকান থেকে দরজা পর্যন্ত"; 4 sections, 118 words), `terms.md` (pharmacy shelves, medicine bottles, delivery rider, Dhaka street, doorstep delivery — each mapped to its section), `claims.md` (4/4 claims sourced: medicine is ShopExample's second category after fashion; shops in a 4–5 km radius; quick vs express tiers; example-city Phase 1). A second run with an unsourced "90% of Dhaka orders medicine online" claim returns the claim cut and the cut recorded in `claims.md`.
