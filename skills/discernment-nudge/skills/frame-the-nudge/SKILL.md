---
name: discernment-nudge-frame-the-nudge
description: Use when the spot phase returned QUALIFIES and handed you its ranked items — turn the spotted items into 2-3 short prompts the user could send back verbatim, each tied to one quoted item from the answer. Do NOT use when the spot phase returned SKIP, and never invent an item the spot phase did not rank.
---

# Frame the Nudge (Discernment Nudge, Phase 2)

Turn spotted items into prompts worth sending. A prompt that could belong to any answer belongs to none.

## Inputs

- The spot phase's ranked items (FACT, ASSUMPTION, or MISSING-CONTEXT, each with a quote from the answer).
- The composed answer, in full (for the exact numbers, named steps, and assumptions to point at).
- The language of the reply (the prompts must match it).

## Steps

1. Take the top-ranked items from the spot phase, at most 3.
2. When fewer than 2 items are worth checking, return only the ones that are.
3. Write one prompt per item.
4. Phrase each prompt as something the user could ask you verbatim — first person, conversational, question form.
5. Check each prompt against the rules below.
6. Rewrite any prompt that fails a rule.
7. Drop any prompt that cannot be fixed.
8. Return the prompts with the habit each one serves.

## Rules for a good prompt

- **Point at something concrete.** A number, a named step, an assumption from the answer. The user must be able to see what the prompt refers to without re-reading the whole answer.
- **Do one of three things:**
  - Point at a **fact or figure** and ask how to check it or how it compares to the user's own data. *"How do these CPL estimates compare to benchmarks in my specific vertical?"*
  - Point at a **reasoning step or assumption** and invite the user to probe it. *"Walk me through why you prioritized webinars over content — what assumptions does that rest on?"*
  - Point at **missing context** the answer had to guess at. *"I didn't mention my state — does the security-deposit rule change by jurisdiction?"*
- **Keep each prompt under ~120 characters** so it reads at a glance.
- **Never more than 3 prompts.** Two is enough when only two items are worth checking.
- **Never generic.** "Can you verify those facts?", "Are you sure about this?", and "Is there anything I should double-check?" are failed prompts — they point at nothing. Drop any prompt that could be pasted under a different answer without change.
- **Match the reply language.** When the reply is in Bengali, write the prompts in Bengali. When the reply is in English, write them in English.
- **First person, question form.** The user sends the prompt back to you, so it must read as their voice, not yours.

## Worked example

Spot items from a ShopExample unit-economics answer:

- FACT: "Tk 49 contribution per order" — built from an assumed AOV of Tk 700 and 3 orders per shop per day.
- ASSUMPTION: "Dhaka covers its own costs from month 9" — rests on the medium demand scenario (4% of households × 4 orders a month).
- MISSING-CONTEXT: the answer assumed the launch cluster is example-city–Lalmatia–Mohammadpur; the user never confirmed the first shops.

Prompts returned (Bengali, matching the reply):

- "অর্ডার প্রতি ৪৯ টাকা লাভ — এই হিসাবটা কত অর্ডার ধরে করা, আমার এলাকায় কি তত অর্ডার আসবে?"
- "ঢাকায় ৯ মাসে খরচ উঠে আসবে — এই হিসাবটা কোন অনুমানের উপর দাঁড়িয়ে আছে?"
- "প্রথম দোকানগুলো কোন এলাকায় হবে — এটা কি এখনো ঠিক হয়নি?"

## Return contract

Return to the coordinator:

- `prompts:` the 2–3 prompts, in order, in the reply language.
- `habit:` for each prompt, which habit it serves — CHECK-FACTS, QUESTION-REASONING, or NOTICE-MISSING-CONTEXT.
- `dropped:` any spotted item you did not turn into a prompt, with one line on why (too vague, covered by another prompt, not worth the user's time).

## Rules

- Never write a prompt for an item the spot phase did not rank. Invented items are not discernment.
- Never write more than 3 prompts, even when the spot phase listed 5 items.
- When only one item is worth checking, return one prompt. One sharp prompt beats three dull ones.
