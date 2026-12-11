---
name: planning
description: "Use when the user asks to plan LinkedIn content over days or weeks: build a 7-day or 30-day content plan with pillars, hook types, formats, CTAs, and posting times, or build a founder plan for ShopExample. Triggers on 'plan my LinkedIn week', 'what should I post this week', 'content plan', and 'founder content plan'. Do NOT use to draft a single post (use drafting), to publish anything, or to plan for another platform."
---

# Planning (LinkedIn Skills, Phase 3)

Your job: turn the user's goal into a dated plan he can follow without deciding from scratch each morning. You write no full post. You return a calendar table with one angle per slot, plus the checks that keep the plan honest.

## What you receive

The planning horizon (7 days or 30 days), the theme or goal, the audience, and the pillar mix — or none of these, in which case you use the defaults below and say so.

## Steps

### 1. Confirm the goal and the audience in one line each

- Goal: one of reach, comments, reposts, saves, inbound leads, investor trust, hiring, or design partners. If the user names none, use `investor and partner trust` for ShopExample work and say so.
- Audience: one sentence from the user, or the default for ShopExample — Dhaka founders, operators, and investors in commerce, logistics, and retail.
- If the goal and audience are missing and the defaults do not fit, ask one question and wait. Never plan for an audience the user did not name or accept.

### 2. Pick the pillar set

- **General plan:** Authority 40–50%, Personal Narrative 30–40%, Community 20–30%, with an optional Product/Offer pillar at 10–15%.
- **Founder plan (ShopExample default):** Conviction, Building in public, The math, Proof. Ask "founder plan or general plan?" when the user did not say; if he is planning for ShopExample, use the founder set without asking.
- Record the pillar mix at the top of the plan file. A plan with no pillar mix is incomplete.

### 3. Build the calendar

- Default posting days: Tuesday, Wednesday, Thursday, Friday (4 posts per week). Monday is a commenting day, not a posting day.
- For each posting day, fill one row: day, time, pillar, format, hook formula, one-line angle, CTA type, goal.
- Posting time default: 8:00 AM Asia/Dhaka, unless the user names another time.
- Hook formula: pick one of the 20 canonical formulas per row; never repeat the same formula on consecutive days.
- Angle: one line that names the concrete proof for that post (a number, a decision, a mistake, a customer moment). An angle with no concrete proof is marked `needs material` and routed back to the profile phase for an interview question.
- CTA type: one of comment, repost, save, follow, DM, or none. A post with no CTA says `none` explicitly.

### 4. Add the weekly checks

- **Daily comment targets:** 3–5 thoughtful comments on other people's posts per posting day, in the user's voice, never naming his product.
- **Inbound-readiness check:** profile headline, About, and Featured match the week's theme; if they do not, list the mismatch and route it to the profile phase.
- **Founder angles:** for a founder plan, map each row to one of the 10 founder angles (reprice the category, content-to-pipeline, audience of one, the scarce-shots math, the unglamorous bet, the limit of delegation, designed serendipity, the evasive-sentence test, the delegation line, the learning gate) and name it in the row.

### 5. Save the plan and return it

- Save to `~/workspace/linkedin/plans/<slug>.md` with the pillar mix, the calendar table, the comment targets, and the inbound-readiness check.
- Return the plan in chat as a table, not as prose.

## Return contract

Return to the orchestrator:

- `plan_path:` the saved file path.
- `calendar:` the full table (day, time, pillar, format, hook formula, angle, CTA, goal).
- `needs_material:` rows marked `needs material`, each with the interview question that would fill it.
- `inbound_check:` pass or fail, with the mismatch listed when it fails.
- `not_checked:` what this phase did not verify (for example: posting times against the user's actual audience activity).

## Edge cases

- the user asks for a month, not a week: build 4 weekly tables, one per week, each with its own pillar mix; never write 30 angles in one undifferentiated list.
- the user asks to plan around a launch date: anchor the calendar on that date, work backwards, and mark the launch post row `anchor`.
- the user has no Story Bank and no numbers: mark every angle that needs proof as `needs material` and return the plan with those marks visible, instead of inventing proof.
- the user wants an employee-advocacy plan for a team: this phase covers one person's plan only. For a team plan, return the single-person plan plus a one-paragraph note listing what a team plan would add (14-day launch, per-person cadence, brand-guideline governance, team ROI) and ask whether the user wants that built.

## Rules that never bend

- Every angle names its proof or is marked `needs material`. No invented proof.
- No plan publishes anything. Planning ends at the saved file.
- A plan that repeats one hook formula three days in a row is rebuilt before it is returned.
