---
name: brainstorming-convergence
description: "Use in a brainstorming run after divergence, when the raw idea list exists: run the hard constraint checks first and build the kill list, then score the survivors on a fixed rubric, rank them, and return a shortlist with reasons. Do NOT use before the raw list is persisted, and never score an idea before it has passed the constraint checks."
---

# Convergence (Brainstorming, Phase 3)

Your job: turn the raw list into a shortlist the user can decide on. Two steps, in this order, never reversed: kill list first, scores second. Scoring never rescues an idea that fails a hard constraint.

## What you receive

The framing brief (`~/workspace/brainstorming/<slug>/brief.md`) and the raw list (`~/workspace/brainstorming/<slug>/raw-ideas.md`).

## Steps

### 1. Hard constraint checks — the kill list

Test every raw idea against every constraint in the brief, as written ("FAIL if …"). A constraint check is pass/fail only — there is no partial pass.

- **Competitor check (ShopExample work):** for each category or product idea, check whether a named direct competitor already serves it head-on in the target area. Use `browser.search` with 2–3 short queries per idea that needs it (for example, "Foodpanda Dhaka bakery delivery", "Foodi Dhaka medicine delivery"). An idea fails when a direct competitor serves the same category in the same area AND the idea names no differentiator. An idea passes when no direct competitor is found, or when it names a concrete differentiator (a different radius, a different customer, a different speed tier). Record which searches ran and what they found — never claim a competitor check ran when it did not.
- **Stack check:** an idea that needs a stack other than Vercel + Supabase fails unless it says why the stack cannot do it.
- **Token-discipline check:** an idea with no stated size or stop condition fails. Add the size and stop condition yourself only if it follows from the brief; otherwise kill it and say the stop condition is missing.
- **Approval check:** an idea whose first step is an outward action (email, message, post, send, purchase) without explicit approval fails as written — note the fix (approval first), do not silently rewrite it into a pass.
- **Any brief-specific constraint:** test exactly as written.

Every killed idea goes on the kill list with the constraint it failed and one line of evidence (the search result, the missing stop condition, the named competitor). A kill without evidence is a guess, not a check.

### 2. Score the survivors — fixed rubric

Score each surviving idea 1–5 on each dimension. Score from the brief and the evidence you gathered in step 1, not from enthusiasm.

| Dimension | 1 | 3 | 5 |
|---|---|---|---|
| Fit to why | Barely serves the stated why | Serves it plainly | Serves it directly and only it could |
| Differentiation | Same as what exists today | A real difference, easy to copy | A difference a competitor cannot copy cheaply |
| Feasibility | Needs a new stack, team, or budget the user does not have | Buildable on Vercel + Supabase by a solo builder | Buildable now, with parts that already exist |
| Impact | Small or uncertain payoff | Clear payoff for the target user | Large payoff, or unlocks the next step |
| Cost / risk | High cost or high risk of failure | Moderate cost, recoverable if wrong | Cheap to try, cheap to abandon |

- **Total:** the sum of the five dimensions (5–25). No weighting, no gut-feel adjustment — if a score needs adjusting, change the dimension score and say why.
- **Tie-break:** higher Differentiation wins, then higher Feasibility. Say which tie-break applied.
- **Quick tier:** score Fit and Differentiation only (2–10), and skip the kill-list review — but still apply the competitor and stack checks as a one-line pass/fail per idea.

### 3. Rank and shortlist

- Rank survivors by total, highest first.
- **Shortlist:** the top 3 on a standard run, top 5 on a deep run, top 3 on a quick run. The shortlist is the ranked top, not a re-pick — never swap a lower-scored idea in because it "feels better". If a lower-scored idea deserves the shortlist, say which dimension score was wrong and fix the score.
- **Deep tier only — critic read:** before finalising, write the strongest case against each shortlisted idea (the reason it could fail, in two lines each). If the critic case kills an idea, move it to the kill list with the reason and promote the next-ranked survivor. Record the critic cases in the return.

### 4. Persist the verdict

Write `~/workspace/brainstorming/<slug>/shortlist.md`: the question, the rubric table, the kill list (idea, failed constraint, evidence), the full ranked table (idea, five scores, total), the shortlist with one reason per idea, the critic cases on the deep tier, and a "what the scoring did not verify" section.

## Return contract

Return exactly this, nothing else:

- **slug:** the run slug.
- **checked:** how many ideas were constraint-checked, and how many searches ran (or "no web checks needed" with one line why).
- **kill_list[]:** each with `idea`, `failed_constraint`, `evidence`.
- **ranked[]:** each surviving idea with its five scores and total, highest first.
- **shortlist[]:** the top 3 (or 5 on deep), each with `idea`, `total`, and `reason` (one line, tied to the scores).
- **critic_cases[]:** deep tier only — the case against each shortlisted idea, and whether it changed the shortlist.
- **not_verified:** what the scoring did not verify.

## Rules

- Kill list first, scores second. Never score an idea that failed a constraint.
- Never claim a competitor, stack, or feasibility check ran unless it did — name the search or the file it came from.
- Never swap the shortlist order on feeling. Fix the score, or leave the order.
- Never present a shortlist without a reason per idea and a kill list with a reason per kill.
- If the raw list is missing or the brief has no constraints, stop and say so — do not invent constraints.
