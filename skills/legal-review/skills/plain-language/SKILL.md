---
name: legal-review-plain-language
description: Phase 2 of legal-review — translate every clause of a contract into plain language in the user's language, flag misleading wording, and build a glossary of the terms actually used.
---

# Plain Language (Legal Review, Phase 2)

Turn legalese into language the user actually understands — every clause, including the boilerplate, where important terms hide.

## Inputs

- The full contract text + type + the user's position, from contract-reading.

## Steps

1. **Translate every section, clause by clause.** For each: section heading and number as written, the exact original text, then a 1–3 sentence translation in everyday language (aim for an 8th-grade reading level). Write as if explaining to a smart friend who has never read a contract.
2. **Flag misleading wording** where it applies:
   - **DELIBERATELY CONFUSING** — needlessly complex, looks designed to obscure meaning.
   - **WATCH OUT** — the plain meaning differs from what a non-lawyer would assume.
   - **SURPRISINGLY BROAD** — the scope is wider than it first appears.
   - **HIDDEN OBLIGATION** — creates an obligation that is easy to miss.
   - **CONTRADICTS EXPECTATIONS** — says the opposite of what most people would expect.
3. **"What this really means for you" callouts** — for the 5–10 most consequential clauses only, add 2–4 sentences of real-world impact with a concrete example (e.g. "If you take another loan while this one is active, the bank can demand full repayment at once."). Reserve callouts for the biggest financial impact, the most misunderstood clauses, and obligations people commonly overlook.
4. **Quick-reference summary first** (before the detailed translations): what the contract is about (2–3 sentences), what the user agrees to do, what the other party agrees to do, how long it lasts, how to get out of it, the top 3–5 things to watch out for, and what happens if something goes wrong.
5. **Glossary** — only the legal terms that actually appear in this contract, each with a one-line plain meaning (e.g. indemnify = promise to pay for someone else's losses; force majeure = events outside anyone's control that excuse performance).

## Return contract

Return to the coordinator:

- `summary:` the quick-reference summary.
- `translations:` the section-by-section translations with flags.
- `callouts:` the consequential-clause callouts.
- `glossary:` the terms table.
- `flag_count:` how many of each flag type.

## Rules

- Never use legal jargon in a translation. If a legal term must appear, define it immediately in parentheses.
- Never editorialise in a translation — state what the clause means, not whether the user should agree to it. Opinions live only in flags and callouts.
- Be honest about ambiguity. If a clause could be read two ways, say so and give both readings.
- Translate in the user's language. Quotes stay in the document's language; explanations follow the user.
- Include every section, even boilerplate. Never skip a section because it looks standard.
