---
name: skill-router-best-pick
description: Phase 2 of skill-router — score the candidate skills routing found for each part, then run a combination-value analysis: estimate each skill's marginal gain on top of the set already chosen, name the synergies between skills, weigh gain against cost, and grow the set one skill at a time until the next addition adds less than it costs — pick the single best skill, or the combination of skills that genuinely beats it — however many that takes — with one line of reasoning per pick, per rejection, and per stop.
---

# Best Pick (Skill Router, Phase 2)

Routing finds the candidates. This phase decides — and explains the decision. The question is not "which skills fit?" but "how much better does the result get with each skill I add, and when do I stop adding?"

## Inputs

- Routing's verdict: per part, the candidate set (all skills that genuinely fit, with one fit line each) or `single: <skill>`.
- The task, in the user's own words — the exact verb and the exact output matter more than the category.

## Steps

1. **Fast path — one candidate.** If a part has exactly one fitting skill, confirm it in one line and move on. No scoring ceremony for an obvious pick.
2. **Score the candidates, per part.** Four axes, high / medium / low each:
   - **Fit** — how exactly the skill matches THIS task's verb and output, not only its category. A skill built for the exact job beats a general one.
   - **Quality evidence** — what the skill's method adds to the output: a verification pass, a rubric, a domain checklist, a tested workflow. A skill with a verification gate beats one that only "does it".
   - **Cost** — every extra skill costs context and turns. A skill must pay for itself with a clear gain in the output.
   - **Order** — can the skills chain (one's output feeds the next) or genuinely split the work (one finds, one judges)? If they would do the same work twice, they do not chain.
3. **Combination-value analysis — the decision method.** Scoring ranks candidates; this analysis decides the SET. Run it per part, in this order:
   - **3a. Baseline.** Take the single best-scoring skill alone. Write down, in one sentence, the result it gives on its own — that is the floor every addition must beat.
   - **3b. Marginal gain, one skill at a time.** For each remaining candidate, ask: "what does the result gain if I add THIS skill on top of the set I already have?" The gain must be named in one concrete sentence — a check it adds, a section it writes, a failure it prevents, a handover it removes. If no concrete gain can be named, the skill adds nothing on top of this set — it is out, whatever its score was alone.
   - **3c. Synergy.** Name the pairs or triples whose combined value is bigger than the sum of their parts, in one line each. Two kinds count: a **chain synergy** — one skill's output becomes the next skill's input (research → write → send; spec → build → verify); and a **check synergy** — one skill verifies the work of another against a shared artefact (verification-before-completion checks the build against the spec that to-spec wrote — neither skill alone can do that). "They work well together" is not a synergy — name the mechanism.
   - **3d. Cost check.** Each added skill costs context, turns, and one more handover seam where meaning can leak. Weigh the named gain against that cost. A small gain — polish, a nicer format, a check that duplicates one already in the set — does not pay for a whole extra skill run.
   - **3e. Grow, then stop.** Start from the single best. Add the candidate with the largest named marginal gain, re-check synergy and cost, then repeat. STOP when the next best addition's gain is smaller than its cost, or when it duplicates work already covered, or when no concrete gain can be named for it. The optimal set size is wherever the gain curve flattens: 1 when the single best already covers the part's output, 10 when each addition still adds a named, concrete gain. There is no cap either way — and no minimum either.
   - **3f. Diminishing-returns check.** After each addition, re-ask: does the set still have a hole the next candidate fills? If the hole is gone, stop — adding more skills past a complete set only adds seams.
4. **Rule 1 — single best.** If no addition passes the marginal-gain test in step 3, pick exactly the single best. Name, in one line each, why every other candidate was NOT picked (wrong fit, weaker method, same work twice, gain smaller than cost).
5. **Rule 2 — best combo.** If additions pass the test, pick the ordered set — two, three, or more — that the analysis produced. State the order, each skill's marginal contribution, the synergy lines, and the stop reason (step 3e). Never pad a combo with a skill that adds nothing; a smaller combo that beats the single best is better than a bigger one that only ties it.
6. **Ties go to fewer skills.** If two picks tie on fit + quality, the single skill wins. If two combos tie, the smaller one wins. If still tied, the more specific skill wins.
7. **Hand the pick on.** The pick replaces routing's candidate set: one skill (or one ordered combo) per part, plus the combination-value record (step 3). Gap parts (no candidates at all) pass through unchanged to gap-detection.

## Worked example — why the analysis changes the pick

Task part: "recalculate §12 of the ShopExample business plan for example-port-city month 11 / Gazipur month 20, and prove every number."

- Candidates: `startup` (financial-model phase), `financial-statements`, `validate-data`, `writing-plans`.
- Baseline: `startup` alone gives a rebuilt §12 model with the new months — the numbers exist, unproven.
- Marginal gains: `financial-statements` adds the old-vs-new variance table (shows exactly what changed and by how much — one concrete gain). `validate-data` adds the five-check QA gate (a wrong number gets caught before submission — one concrete gain). `writing-plans` adds nothing on top: it writes implementation plans for code builds, not financial variance.
- Synergy: `startup` → `financial-statements` → `validate-data` is a chain synergy — the model feeds the variance table, and the QA gate checks the variance table against the model, so a number that is wrong in the model fails twice instead of never.
- Cost check: each addition costs one run, but a wrong §12 number blocks a Tk 20,00,000 submission — the gain outweighs the cost for both additions.
- Stop: after `validate-data`, the next candidate (`writing-plans`) has no named gain, so the set stops at 3. Pick: `startup` → `financial-statements` → `validate-data`, set size 3, because 2 leaves the numbers unproven and 4 adds a skill with no gain.
- Contrast: the same analysis on a part like "confirm at the branch that the template is accepted" stops at 0 skills — no candidate has a named gain over doing it in person, so the part passes to gap-detection as DO-IT-DIRECTLY.

## Return contract

Return to the coordinator, in a few lines:

- `pick:` per part — the single skill, or the ordered combo (e.g. `deep-research → documents → email-management`).
- `why:` one line per picked skill — what it contributes; and one line per rejected candidate — why it was not picked.
- `combination-value:` per part — the baseline (single best alone, in one sentence); each added skill with its marginal gain in one line; each synergy in one line; `stop:` why the set stopped at this size — the next candidate, what it would have added, and why that was not worth it; `set-size:` N, with one line on why N and not N−1 or N+1.
- `combo-beats-single:` one line, only when the pick is a combo — why the combo's output is better than the single best alone.
- `confidence:` high / medium / low, per pick. Low means the scoring was close — say so, and the coordinator may send that part to gap-detection instead of forcing a shaky pick.

## Rules

- Score the task, not the category. "Best for writing" is not the question — "best for THIS document, for THIS user" is.
- A skill that "kind of" fits scores low on fit, however famous it is. Stars and popularity are not a score — fit and method are.
- A gain that cannot be named in one concrete sentence is not a gain. "It makes it better" names nothing — name the check, the section, or the failure it prevents.
- A synergy that cannot be named is not a synergy. "They work well together" is not a mechanism — name the chain or the check.
- The stop reason is part of the pick. A set with no stated stop reason is unfinished reasoning — the coordinator sends it back.
- Never add a skill "for completeness" or "in case it helps". Every skill in the set must earn its place with a named gain that survives the cost check.
- Never run two skills on the same work. If two candidates would do the same step, pick one and drop the other, with the reason in one line.
- Never pad a combo. If removing a skill from the combo changes nothing in the output, it was never in the combo.
- The reasoning is the deliverable's proof: one line per pick, one line per rejection, one line per stop. A pick with no reason is a guess, not a decision.
