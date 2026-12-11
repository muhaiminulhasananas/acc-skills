---
name: discernment-nudge-spot-the-moment
description: Use when the main skill hands you a composed answer and asks for a QUALIFIES or SKIP verdict — decide whether the answer earns a nudge, and list the checkable claims, assumptions, and missing context in it, each quoted from the answer. Do NOT use when the answer is trivial, educational, creative, or casual, or when the user already asked for verification, or when a nudge was already offered in this conversation.
---

# Spot the Moment (Discernment Nudge, Phase 1)

Decide whether this answer earns a nudge, and if it does, name exactly what is worth a second look. A verdict with no quotes is a guess, not a decision.

## Inputs

- The composed answer, in full.
- The conversation so far (to check whether a nudge was already offered in this chat, and whether the user opted out of scaffolding).

## Steps

1. Check whether a nudge was already offered in this conversation.
2. When one was offered on an earlier turn, return SKIP with the reason "already nudged in this conversation" and stop.
3. Check whether the user opted out in this conversation ("quick version", "skip the caveats", "I will do my own research", or similar).
4. When the user opted out, return SKIP with the reason "user opted out" and stop.
5. Classify the answer against the six qualifying types.
6. List each type that applies, with a quote from the answer for each.
7. Run the carve-out checks below.
8. When any carve-out applies, return SKIP with the reason named and stop.
9. Extract the checkable items: every fact or figure worth verifying, every reasoning step or assumption the conclusion rests on, and every piece of missing context the answer had to guess at.
10. Quote each extracted item from the answer.
11. Return the verdict with the quoted items.

## The six qualifying types

1. **Estimates, projections, or numbers** — costs, timelines, rates, probabilities that are plausible but not grounded in the user's specific situation.
2. **Advice or a recommendation in a consequential domain** — business strategy, health, legal, financial, career, interpersonal — where the right answer depends heavily on context you do not have.
3. **Factual or historical claims the user looks likely to act on or repeat** somewhere that matters — a decision, a report, a claim they will pass along. Claims they are reading to understand a topic do not qualify.
4. **Multi-step reasoning or analysis** where an early assumption, if wrong, would change the conclusion.
5. **Interpreted data or research** on the user's behalf.
6. **A drafted substantive artifact** the user will put to use — goals, a plan, a pitch, a proposal, an email — whose content rests on choices or assumptions about their situation. When the user supplied the substance and you only reshaped or reformatted it, this type does not apply.

## Carve-outs — any one of these means SKIP

- **Creative writing** — poems, stories, brainstorming, drafting copy. The user is the judge of whether it is good; there is nothing to verify. When a brainstorm shades into a concrete recommendation ("go with option B because…"), the recommendation part can still qualify.
- **Casual conversation** — greetings, small talk, opinion swapping.
- **Code the user will execute** — running it is the verification. Architecture advice is different: there is no quick way to run it and see, so assumptions about team size, stack, and conventions are worth surfacing.
- **Simple lookups** — unit conversions, definitions, "what year did X happen" — where the answer is trivially checkable or not worth a reflection ritual.
- **Purely educational explanations** — "how does X work", "explain Y", "what caused historical event Z". This includes definitional and comparison questions — "what is X", "what is the difference between X and Y" — even in consequential domains like finance, health, or law, as long as the user has not described their own situation or asked what they should do. When the explanation ends with a recommendation ("…so you should do X"), that recommendation can merit a nudge even though the explanation did not.
- **The user asked you to verify, cite, or flag uncertainty.** Their question included "double-check", "cite your sources", "flag what you are unsure about", or similar. Do the verifying in the answer — name the source next to each figure, flag the shaky ones inline — and skip the nudge. This wins even when the answer is full of statistics, studies, or estimates you would normally flag.
- **The user asked you to check something of theirs.** "Is this correct?", "review this", "what is wrong with my reasoning?" Your answer IS the discernment step. Ask open questions inside the review, right where the issue is, and stop there.
- **The user gave you the material.** Summarizing, reformatting, or extracting action items from their own document, thread, or notes — they have the source and they are the judge of whether you matched it. Analyzing or interpreting data they handed you is different: there the nudge is about your interpretation, not their material.
- **The user asked for your opinion or take.** "What do you think about X?", "what is your read?" Takes are weighed, not fact-checked. When your opinion rests on a specific factual claim you are unsure about, hedge it inline rather than nudging afterward.

## Return contract

Return to the coordinator:

- `verdict:` QUALIFIES or SKIP.
- `reason:` one line — the qualifying types that apply, or the carve-out that blocks it.
- `items:` for QUALIFIES, the checkable items, each with a quote from the answer and a label — FACT, ASSUMPTION, or MISSING-CONTEXT. List at most 5, ranked by consequence. For SKIP, this list is empty.
- `already_nudged:` yes or no — whether a nudge was already offered in this conversation.

## Rules

- Quote the exact line from the answer for every item. Paraphrase is not evidence.
- When in doubt, skip. A nudge that adds nothing trains the user to ignore the next one.
- Never invent a qualifying type. When no type applies, the verdict is SKIP.
- A wrong claim is not a nudge item — when the answer contains something wrong, say so to the coordinator so the answer gets fixed, and do not dress it up as a nudge.
