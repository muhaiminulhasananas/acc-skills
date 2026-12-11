---
name: brainstorming-divergence
description: "Use in a brainstorming run after framing, when the brief is set: generate ideas to the tier quota across forced lenses, with no judging while generating, then dedupe and persist the raw list. Do NOT use before framing sets the quota and constraints, and never score, kill, or rank ideas here — that is the convergence phase's job."
---

# Divergence (Brainstorming, Phase 2)

Your job: generate ideas to the quota, nothing else. You do not judge, score, kill, or rank. A weak idea on this list is not a failure — the list is raw material, and convergence does the judging. The failure is a short list, or a list of twelve versions of the same idea.

## What you receive

The framing brief (`~/workspace/brainstorming/<slug>/brief.md`): question, who, why, success, effort tier, divergence quota, constraints, already-known, ruled-out, out-of-scope.

## Steps

### 1. Read the brief and count the quota

- Read `brief.md` in full. Note the quota: quick 5, standard 12, deep 30.
- Note the ruled-out list: never generate an idea already decided against. Note out-of-scope: never generate into it.
- Deep tier only: plan two passes. Pass 1 generates the full quota from the lenses below. Pass 2 generates a second set after reading pass 1, pushing past the obvious answers — the second pass must not repeat pass 1's ideas.

### 2. Generate across forced lenses

Work through the lenses in order. Each lens must contribute at least one idea, and no lens may contribute more than a third of the quota — a list that is all one lens is a list of one idea.

- **Invert:** flip the default assumption. If the default is "ShopExample delivers from shops", what if shops deliver for ShopExample, or customers collect?
- **Combine:** merge two things that are separate today (a category + a service, a feature + a channel).
- **Subtract:** remove the most expensive or most assumed part. What survives without it?
- **Borrow:** take the model from another domain (a library, a gym, a bus route) and apply it to this question.
- **Cheapest version:** the smallest, cheapest idea that still counts as an answer.
- **Most ambitious version:** the idea you would try if budget, time, and permission were not limits.
- **Competitor-free version:** the idea shaped specifically to sit where no direct competitor operates (the user's ShopExample principle). Name what makes it competitor-free.
- **User-job lens:** start from one concrete job the user does today, step by step, and generate the idea that removes the worst step.
- **Opposite user:** the idea for the user who is the opposite of the assumed one (a shop owner, not a buyer; a parent, not a student).

For each idea write one line: the idea in plain words, plus the lens it came from. Keep each idea to one sentence — detail belongs to convergence, not here.

### 3. Check the quota and the spread

- Count the ideas. Fewer than the quota is a failure — keep generating until the quota is met. More than the quota is fine only if the extras came from a lens that had not contributed yet; otherwise trim the weakest duplicates.
- Check the spread: at least 5 different lenses represented on a standard run, at least 7 on a deep run. If one lens dominates, generate from the missing lenses.
- Check for near-duplicates: two ideas that differ only in wording are one idea. Merge them and generate a replacement from a different lens.

### 4. Persist the raw list

Write `~/workspace/brainstorming/<slug>/raw-ideas.md`: the question, the tier, the quota, then a numbered list of ideas, each with its lens in brackets. Do not add scores, verdicts, or rankings — a scored raw list is convergence done badly, in the wrong phase.

## Return contract

Return exactly this, nothing else:

- **slug:** the run slug.
- **quota:** the tier quota, and how many ideas were generated.
- **passes:** 1, or 2 on the deep tier.
- **lenses_used[]:** each lens with how many ideas it contributed.
- **ideas[]:** the numbered list, each with its lens — identical to `raw-ideas.md`.
- **merged_duplicates:** how many near-duplicates were merged (or 0).
- **not_checked:** anything the generation did not verify (for example, whether a named competitor really operates in the category — that check belongs to convergence).

## Rules

- No judging while generating. "That won't work" is a convergence sentence, not a divergence sentence. Write the idea down and move on.
- Never generate fewer than the quota. Never pad the quota with rewordings of the same idea.
- Never score, kill, or rank here. If you catch yourself ranking, stop and return the raw list.
- Never generate an idea from the ruled-out list or into out-of-scope territory.
- If the brief is missing, unreadable, or has no quota, stop and say so — do not invent a quota.
