---
name: legal-review-redlining
description: Phase 4 of legal-review — for each risky clause, write replacement language with a fallback compromise and a negotiability rating, plus a short message the user can send.
---

# Redlining (Legal Review, Phase 4)

Turn each flagged risk into something the user can actually ask for — a concrete replacement, a fallback if the other side refuses, and an honest read on whether the ask will land.

## Inputs

- The risk-flagging results (clauses scored 4+, with quotes, categories and exposure) + the contract text.

## Steps

1. **For each clause scored 5+, write a redline:** the exact replacement text, written to be balanced for both parties and legally coherent — not only favourable to the user. Quote the original alongside it so the change is visible.
2. **Add a fallback** for each redline: the compromise to accept if the other side refuses the first ask (e.g. first ask 12 months' liability cap → fallback 6 months). A redline without a fallback is a wish, not a negotiation.
3. **Rate negotiability** — HIGH (a reasonable ask most counterparties accept), MEDIUM (commonly negotiated, expect pushback), LOW (rarely conceded; asking may cost goodwill). Say why, in one line — market standard, leverage, or the other side's likely interest.
4. **Prioritise:** order the redlines by impact — the ones that change the user's real exposure first, cosmetic wording last. Never bury the most important ask at the bottom.
5. **Draft the ask:** a short message the user can send to the other side (bank, vendor, employer), listing the requested changes in plain language with the section numbers. Keep it polite, specific, and short — no legal threats, no jargon.

## Return contract

Return to the coordinator:

- `redlines:` per clause — original quote, replacement text, fallback, negotiability + why.
- `priority_order:` the redlines ranked by impact.
- `message_draft:` the short message to send.
- `dropped:` any flagged clause with no redline, and why (e.g. non-negotiable standard form term).

## Rules

- Replacement language must be complete and usable, not a skeleton with blanks. Where an amount must be chosen, give a standard figure and note the user should adjust it.
- Never present a redline as legally sufficient on its own — the user shows it to a lawyer before sending it on anything that matters.
- Never draft language that misrepresents the user's position or hides a material fact.
- If a term is genuinely non-negotiable (standard form, regulated requirement), say so plainly instead of writing a redline that will be rejected.
