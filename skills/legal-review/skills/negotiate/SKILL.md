---
name: legal-review-negotiate
description: Phase 7 of legal-review — turn the risk-flagging scores and redlining output into a negotiation strategy: a counter-proposal for each unfavorable clause scored 4+, priority tiers, a concession order, and a short ready-to-send message to the other side.
---

# Negotiate (Legal Review, Phase 7)

Build the strategy for a contract the user has already had reviewed — what to ask for, in what order, what to trade away, and what to hold. This phase is the strategy layer. Redlining (Phase 4) writes replacement language clause by clause; this phase decides which asks matter most, how to frame each ask so the other side can accept it, and what to concede when the other side pushes back. Do not repeat the redlining work clause by clause — use its output and add the strategy on top of it.

## Inputs

- The risk-flagging results: the matrix of clauses scored 4+, with exact quotes, categories, scores and exposure estimates, plus the missing-protections list and the top 5 fixes.
- The redlining output: replacement text, fallback position and negotiability rating for each redlined clause, in priority order.
- The contract type, the parties, and the user's position (the party who did not draft the document).

## Steps

1. **Take the scored clauses as given.** Work from the risk-flagging matrix and the redlining output. Do not re-score clauses from scratch. If a clause scored below 4, leave it out of the strategy. If risk-flagging and redlining disagree on a clause, flag the disagreement in one line and follow the higher score.
2. **Write one counter-proposal for each unfavorable clause scored 4+.** Each counter-proposal carries five parts:
   - **Original quote:** the exact contract text, with its section number.
   - **Plain-English problem:** what the clause costs the user in concrete terms — money, time, freedom to act, or liability — and one scenario in which it bites.
   - **Replacement language:** the complete replacement text from redlining, ready to insert. If redlining gave no replacement for a clause, write one here, complete and usable, never a skeleton with blanks. Where an amount must be chosen, give a standard figure (for example a liability cap of 12 months' fees) and note the user changes the figure to fit the deal.
   - **Fallback position:** the compromise to accept if the other side refuses the first ask, taken from redlining. If redlining gave no fallback, state one: a smaller version of the same ask (for example first ask 12 months' liability cap, fallback 6 months). A counter-proposal without a fallback leaves the user with nothing to say when the other side says no.
   - **Talking point:** one diplomatic sentence the user can say or write, framed as good for both sides (for example "a clear cap lets both sides price the risk and sign with confidence"). Never frame it as an accusation, a threat, or distrust of the other side.
   - **Acceptance likelihood:** High, Medium or Low, with a one-line reason. High means the ask matches a market-standard term and costs the other side little. Medium means the ask is a common negotiation point and the user can expect back-and-forth. Low means the ask changes the deal economics or shifts risk in a big way, so the user can expect pushback.
3. **Add counter-proposals for missing protections rated CRITICAL or IMPORTANT.** For each, state the gap in one line ("No clause covers X"), write the new clause to add in full, and give the same talking point, fallback and acceptance likelihood as in step 2. Mark these as additions, not replacements.
4. **Sort every counter-proposal into one of three tiers:**
   - **MUST-CHANGE (deal-breakers):** signing without the fix creates serious risk — uncapped liability, a personal guarantee, a penalty the user cannot pay, a term that blocks the user's livelihood. These are the bottom line.
   - **SHOULD-CHANGE (worth pushing):** the clause is unfavorable and the user gains real protection from the fix, but the user can live with the original if the other side refuses.
   - **NICE-TO-CHANGE (polish items):** small improvements that cost the user little if refused. Include at least 2–3 NICE-TO-CHANGE items in every strategy, so the user holds bargaining chips to concede. If the scored clauses yield fewer than 2, add polish items from the redlining output (clearer wording, a defined notice period, a named contact for notices) and label them as polish items.
5. **Set the concession order.** List the items to concede in order, NICE-TO-CHANGE first, then SHOULD-CHANGE items in ascending order of impact. For each concession, name the trade: the item the user gives up only in exchange for a MUST-CHANGE or SHOULD-CHANGE win. Never trade a MUST-CHANGE item for anything. State the never-concede list by name — the MUST-CHANGE items, in full.
6. **Name the non-negotiable terms.** If a term is a standard-form term or a regulated requirement the other side cannot change (for example a bank's regulatory clause), say so in one line, list it under a separate heading, and write no counter-proposal for it. A counter-proposal that the other side cannot accept wastes the user's leverage.
7. **Draft the message to the other side.** Write a short message or email the user can send to the bank, vendor, employer or shop. Keep it polite, specific and short: a one-line opening, the requested changes in priority order with section numbers and the proposed change in one sentence each, and a one-line close offering a call to discuss. Use placeholders for names and dates: [Contact Name], [Your Name], [Contract Name], [Date]. Frame each change as making the agreement work for both sides. Include no legal threats and no jargon. Put the full replacement language in the strategy document, not in the message body — the message points to it.
8. **Deliver as a document, with the top priorities inline.** Build the strategy document through the documents skill, with the disclaimer at the top. In chat, give the MUST-CHANGE items and the concession order in the user's language, then link the document. Never save the strategy under a fixed filename in the working directory.

## Return contract

Return to the coordinator:

- `strategy:` the counter-proposals in tier order — original quote, plain-English problem, complete replacement language, fallback position, talking point, acceptance likelihood + one-line reason — for each clause scored 4+, plus the additions for missing protections.
- `tiers:` the three tiers with counts — MUST-CHANGE, SHOULD-CHANGE, NICE-TO-CHANGE (at least 2–3 in NICE-TO-CHANGE) — and the one-line reason each item sits in its tier.
- `concession_order:` the items to concede first to last, each paired with the win it is traded for.
- `message_draft:` the short ready-to-send message or email, with placeholders for names and dates.
- `never_concede:` the MUST-CHANGE items by name, plus any term named non-negotiable in step 6 and why it cannot change.

## Rules

- Replacement language must be complete and usable, never a skeleton with blanks. Where an amount must be chosen, give a standard figure and note the user changes it.
- Explain in the user's language: a Bengali user gets Bengali explanations; English contract text stays English in quotes.
- Read, flag and summarize only. Never present as a lawyer, never give a legal verdict, never tell the user to sign or not sign. Every output carries the disclaimer and ends with: confirm everything with a lawyer or the bank before signing.
- Never draft language that misrepresents the user's position or hides a material fact.
- If a term is genuinely non-negotiable (standard form, regulated requirement), say so plainly instead of writing a counter-proposal that will be rejected.
- Never inflate risk. If a clause is standard and fine, say so. If the other side already accepted a redline, mark it accepted and move it out of the strategy.
- Never present an acceptance likelihood as a promise. It is an estimate based on how standard the ask is and what it costs the other side.
