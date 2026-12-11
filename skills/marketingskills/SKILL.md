---
name: marketingskills
description: "Marketing for a small startup: positioning, copywriting, content and SEO (including AI search), conversion, lifecycle email, measurement, social, launch, and pricing — one orchestrated pipeline from 'who is this for' to 'they signed up and stayed'. Use when the user wants to market a product or startup: write or fix page copy, plan content, rank or get cited in AI answers, improve conversions, design email sequences, measure what works, plan social posts, plan a launch, or set a price. Do NOT use for rival ad research (use competitor-ads-extractor), finding or qualifying leads (use lead-research-assistant), or rival deep-dives (use the startup skill's competitor-scout)."
---

# Marketing Skills (Muse)

One pipeline, nine areas, in order. Positioning comes first — every other area reads it before doing anything. Nothing here invents facts: claims need evidence, numbers need a source, and a test result needs its sample size.

## The pipeline

1. **Positioning** — who it is for, what problem it solves, why it wins, in the customer's own words. Saved once, read by all.
2. **Copywriting** — the words on the page, from the positioning.
3. **Content & SEO** — content worth finding, pages worth ranking, answers worth citing.
4. **Conversion** — turn the visitors the first three bring into signups.
5. **Lifecycle** — turn signups into active, staying customers.
6. **Measurement** — know which of the above actually worked, with honest numbers.
7. **Social** — amplify the story on the channels where the audience is.
8. **Launch** — put it in front of people, again and again, not once.
9. **Pricing** — charge for the value, in a way you can learn from.

Dispatch: one `subagent.spawn` per area, brief = the sub-skill file path + full task context (subagents don't inherit context). Areas run in order where one needs the previous result (positioning → copywriting → content); independent areas run in parallel. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## Areas — one sub-skill per area

| Area | Sub-skill | Does |
|---|---|---|
| Positioning | `skills/positioning/SKILL.md` | ICP, differentiation, objections, customer language, brand voice, the shared context doc |
| Copywriting | `skills/copywriting/SKILL.md` | Page copy, headlines, CTAs — diagnosed first, three-question gate, no AI tells |
| Content & SEO | `skills/content-seo/SKILL.md` | Content plan, information-gain gate, SEO audit priorities, AI-search citations |
| Conversion | `skills/conversion/SKILL.md` | CRO diagnosis in impact order, honest A/B testing (hypothesis, sample size, no peeking) |
| Lifecycle | `skills/lifecycle/SKILL.md` | Welcome / nurture / win-back email sequences, onboarding activation |
| Measurement | `skills/measurement/SKILL.md` | Tracking plan, event naming, computed numbers (never eyeballed), attribution limits |
| Social | `skills/social/SKILL.md` | Content pillars, hooks, platform cadence, build-in-public — drafts only, never posts |
| Launch | `skills/launch/SKILL.md` | Owned / rented / borrowed channels, launch-again-and-again, checklist |
| Pricing | `skills/pricing/SKILL.md` | Value-based pricing, value metric, initial-price rules you can learn from |

## Rules that never bend

- **Positioning first.** If no positioning doc exists for the product, build it before writing copy, planning content, or launching. Everything downstream inherits its claims.
- **No invented proof.** No invented stats, customers, testimonials, or results. A claim without evidence is flagged `[NEED: ...]` with what would unlock it — never written as if true.
- **Numbers are computed, never eyeballed.** Rates and deltas come from row-level data via `muse.exec` + Python or a spreadsheet — never by scanning rows and summing mentally. A rate divides a numerator and denominator from the same closed window.
- **A test is a test.** One variable, a stated hypothesis, a pre-decided sample size, no peeking and stopping early. Low traffic means qualitative fixes, not a fake A/B test.
- **Drafts only for social.** This skill writes posts, threads, and scripts — it never posts, publishes, or connects a social account. Instagram and Facebook are never connected. The user posts.
- **Route, don't duplicate.** Rival ads → competitor-ads-extractor. Finding and qualifying leads → lead-research-assistant. Rival deep-dives and weak points → the startup skill's competitor-scout. Pricing numbers (unit economics, runway) → the startup skill's financial-model.
- **One idea per section, one job per email, one CTA per page.** If a draft tries to do everything, it does nothing.

## What this skill is not

- It does not run paid ads, buy media, or touch an ad account — no ad account is connected here.
- It does not do sales outreach or cold email — that is lead-research-assistant's job.
- It does not replace the startup skill — the startup skill owns the business model, the market sizing, and the financial model; this skill owns how the product is presented, found, and adopted.
