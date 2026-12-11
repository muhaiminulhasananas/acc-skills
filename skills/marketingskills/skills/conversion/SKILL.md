---
name: marketingskills-conversion
description: Area 4 of marketingskills — diagnose why a page does not convert (in impact order) and run honest A/B tests: one variable, a stated hypothesis, a pre-decided sample size, no peeking.
---

# Conversion (Marketing Skills, Area 4)

Fix the biggest leak first. Most pages fail on clarity, not on button color.

## Inputs

- The positioning doc — read it first. A page cannot convert on a value proposition the positioning never settled.
- The page: type (homepage, landing, pricing, feature, blog), the ONE conversion goal, where traffic comes from, the current conversion rate and goal if known.
- Whatever evidence exists: the page itself, user feedback, heatmaps or session recordings if the user supplies them.

## Steps

1. **Diagnose in impact order.** Work down this list and stop at the first real failure — do not recommend a CTA tweak when the value proposition is unclear:
   1. **Value proposition clarity** — can a visitor understand what this is and why they should care within 5 seconds? Benefit-focused and specific, in the customer's language?
   2. **Headline** — does it carry the core value, specifically, and match the traffic source's message?
   3. **CTA placement, copy, hierarchy** — one clear primary action, visible without scrolling, copy that says what they get, repeated at decision points.
   4. **Visual hierarchy & scannability** — can a scanner get the message? Most important elements prominent, enough white space, images that support rather than distract.
   5. **Trust signals** — logos, specific attributed testimonials, case snippets with real numbers, placed near CTAs and after benefit claims.
   6. **Objection handling** — price/value, "will this work for me?", implementation difficulty, "what if it doesn't work?" — via FAQ, guarantees, comparisons, process transparency.
   7. **Friction** — too many form fields, unclear next steps, confusing navigation, required info that should not be required, mobile issues, slow load.
2. **Sort the output.** Quick wins (implement now), high-impact changes (prioritize), test ideas (hypotheses to test, not assumptions to ship), and 2–3 copy alternatives for key elements with rationale.
3. **If a test is warranted, design it honestly:**
   - Hypothesis in this form: "Because [observation/data], we believe [change] will cause [expected outcome] for [audience]. We will know this is true when [metric]." A weak hypothesis ("changing the button color might increase clicks") is not a test.
   - One variable per test — otherwise nobody knows what worked. Primary metric tied to business value, secondary metrics for context, guardrail metrics to prevent harm.
   - Pre-decide the sample size and duration from the baseline rate and the lift worth detecting, and commit to it. Do not peek and stop early — a stopped-early "win" is not a win.
   - **Low traffic means no A/B test.** If the page cannot reach the required sample in a reasonable time, say so plainly and ship the qualitative fix instead (clarity, friction, trust). A fake test with 40 visitors per arm proves nothing.
4. **Report the verdict plainly.** What won, by how much, on how many visitors per arm, over how long — and whether the result reached the pre-decided sample. If it did not, the result is "inconclusive", never "won".

## Return contract

Return to the coordinator:

- `diagnosis:` the failing dimension(s) in impact order, with the evidence per failure.
- `quick-wins:` easy changes with likely immediate impact.
- `high-impact:` bigger changes, in priority order.
- `test:` the hypothesis, the single variable, the primary metric, the required sample size and duration — or "no test: traffic too low", with the qualitative fix instead.
- `verdict:` for a finished test — winner, lift, sample, duration, conclusive or not.

## Rules

- Never recommend a change above a deeper failure. A headline test on a page whose value proposition is unclear wastes the test.
- Never report a test result without its sample size and duration.
- Never split traffic on a guess: no hypothesis, no test.
- Form-specific fixes (fields, validation, multi-step, errors) follow the same order — fewest fields that still qualify, errors at the field, progress shown.
