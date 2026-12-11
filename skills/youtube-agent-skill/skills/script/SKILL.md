---
name: youtube-agent-skill-script
description: "Use when the youtube-agent-skill needs its script phase — turning one raw idea into a spoken video script: five hooks written against the 21 formulas in references/hooks.json, scored with scripts/hookscore.py, then the full script with retention beats marked and on-screen notes on every beat. Triggers inside the skill only, when a script, a hook, or an opening line is the ask. Do NOT use for a blog post or article (use content-research-writer), for a script with no idea behind it (run the plan phase first), or for making a claim sound more convincing than the evidence allows."
---

# Script (youtube-agent-skill phase 1)

One idea into a script somebody finishes. The first 15 seconds is the whole job.

## Inputs

- One raw idea, video length target, language (Bengali or English), and the voice profile at `~/workspace/youtube-agent-skill/voice.md` (read it first; if it does not exist, ask for three of the user's own videos, infer the voice, and write the file before drafting).
- Facts the script may use, each with its source. A claim with no source is cut.

## Steps

1. Read the voice profile and the 21 hook formulas in `references/hooks.json`.
2. Write FIVE hooks, each against a different formula, each doing three jobs in the first 15 seconds: confirm the click the title promised, open a question the viewer cannot close, and prove the payoff exists.
3. Score every hook with `scripts/hookscore.py` (English hooks) or by hand against the five properties (Bengali hooks — the scorer's patterns are English, so never report an English-pattern score for a Bengali line). Keep the top two and show both with their scored panels.
4. Write the turn (0:15–0:45): say what the video is going to do, in one sentence, and start doing it. No channel intro, no "before we get started", no subscribe pitch — those are the most common cause of the 0:30 cliff.
5. Write the body: one idea per beat, each beat marked with what is ON SCREEN, not only what is said. A talking head with nothing to look at is a podcast.
6. Write the payoff: deliver the thing the hook promised, explicitly, and say that it is being delivered.
7. Write the close: one ask, not three.
8. Estimate runtime at 150 words per minute and check it against the length target.

## Return contract

- `hooks`: the two best hooks with their scored panels (five properties each, verdict, band, formula name, weakest property with its fix).
- `script.md`: the script beat by beat, with `[ON SCREEN: ...]` on every beat.
- `runtime`: estimated seconds at 150 words per minute, against the length target.
- `formula`: one line naming which formula the winning hook used and why it fits this idea.
- `cut claims`: every factual claim cut for lack of a source, with the reason.

## Rules that never bend

- Never hand over one hook. Five written, two kept, both shown with scores.
- Never invent a number, a result, or a source. A figure with no source is cut or the line is written without it.
- Never write a hook that promises what the video does not deliver, even when it scores high.
- Never open with who the creator is. The subscribe pitch has not been earned yet.
- Bengali hooks are scored by hand against the five properties, with the reason for each property recorded. The English-pattern score is never reported for a Bengali line.

## Example

Input: "ShopExample 10-minute delivery in example-city, Bengali, 60 seconds." Output: five hooks (The Statistic with Tk 71 income / Tk 49 contribution, The Mistake, The Question, The Clock, Direct Address), scored by hand; top two kept — "example-cityte 10 minute-e delivery sombhob, kintu ashol khoroch koto?" (The Question, specificity 78, address 86, stakes 74, curiosity 82, brevity 100, verdict 82 STRONG) and "Order korar 10 minute porei khabar tomar dorjay — kintu rider pay koto?" (The Reveal, verdict 76 STRONG); script in 4 beats with `[ON SCREEN: ...]` on each, runtime 58 s at 150 wpm; 1 claim cut ("example-city has 40,000 households" — no source found).
