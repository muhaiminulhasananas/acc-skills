---
name: youtube-automation-script
description: "Use when the youtube-automation pipeline needs its script phase — turning a research brief into a retention-engineered video script: hook, sections with durations, call to action, and a claims ledger where every factual claim links to a source. Triggers inside the pipeline only, after phase 1 hands over a brief. Do NOT use for a blog post or article (use content-research-writer), for a script with no research brief behind it (run phase 1 first), for a one-line rewrite (edit directly), or for making a claim sound more convincing than the evidence allows (humanizer never does that)."
---

# Script (youtube-automation phase 2)

Turn a brief into a script a viewer finishes. Output is a script plus a claims ledger — never a script alone.

## Inputs

- `<run>/brief.md` from phase 1 (ranked topic, angle, evidence, sources).
- Video length target, language, voice and tone (from the channel profile).
- Format: tutorial, explainer, list, review, or story.

## Steps

1. Draft the hook first: one sentence that names the exact payoff of the video, in the first 15 seconds.
2. Structure the body into timed sections, each with one point, one piece of evidence, and a retention beat (question, example, or turn).
3. Write the call to action last, naming one specific next step for the viewer.
4. Build the claims ledger: list every factual claim in the script with its source URL and a risk level; cut any claim with no source.
5. Run humanizer over the draft to remove AI tells, without changing any claim.
6. Write the script to `<run>/script.md` and the ledger to `<run>/claims.md`, with per-section durations that sum to the length target.

## Composition

- writing-skills owns the draft structure and the review checklist (claims traced, no banned patterns).
- humanizer owns removing AI tells from the draft.
- content-research-writer owns the citation discipline (every claim traced to a source read in full).

## Return contract

- `script.md`: hook, sections with durations, call to action, full narration text.
- `claims.md`: one row per factual claim — claim text, source URL, risk level (low/medium/high); a claim with no source is cut and listed under `cut claims` with the reason.
- `duration`: total seconds, matching the length target within 10%.

## Rules that never bend

- Never invent a statistic, a quote, or a source URL.
- Never write a fake credibility line ("I spent months researching this", "After working with hundreds of people", "Based on the latest research") — the script says only what the evidence supports.
- Never write a hook that promises what the video does not deliver.
- Never let the template path write filler: a section with no point and no evidence is cut, not kept.

## Example

Input: brief rank 1, "Quick vs express: what 10 minutes really costs in example-city", 6 minutes, Bengali. Output: `script.md` — hook "example-cityte 10 minute delivery sombhob, kintu koto takay?" (15 s), 4 sections (quick tier 1–2 km, express tier, rider pay Tk 40, COD), CTA "comment koro: tumi quick na express?". `claims.md` — 6 claims, all sourced (Tk 71 income/order, Tk 49 contribution, Tk 40 rider pay, 86.8% COD, Foodi 15-minute claim, 6–7 km/h Dhaka speed); 1 claim cut ("example-city has 40,000 households" — no source found).
