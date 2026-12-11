---
name: legal-review-risk-flagging
description: Phase 3 of legal-review — score every clause of a contract for risk 1–10, hunt hidden risks, check what protections are missing, and give the contract a safety score.
---

# Risk Flagging (Legal Review, Phase 3)

Score the risk, clause by clause — with the exact text, the category, and what it could cost. Then say what is missing entirely.

## Inputs

- The full contract text + type + the user's position + key terms, from contract-reading.

## Steps

1. **Score every clause 1–10:** 1–3 low (standard, balanced), 4–6 medium (somewhat unfavourable, worth reviewing), 7–10 high (dangerous, financially exposed, heavily one-sided). Judge each clause against these categories:

| Category | What to look for |
|---|---|
| Financial exposure | Uncapped liability, penalty clauses, liquidated damages, payment acceleration |
| Liability transfer | Broad indemnification, hold-harmless, insurance shifted to one party |
| Restrictive covenants | Non-competes, non-solicits, exclusivity, right of first refusal — excessive scope, duration or geography |
| Unclear / ambiguous terms | "Reasonable efforts", undefined key terms, subjective standards |
| Missing protections | No liability cap, no termination for convenience, no force majeure, no dispute resolution |
| One-sided terms | Unilateral amendment, asymmetric termination, one-party approval |
| Unlimited liability | No cap on damages, consequential damages not excluded, uncapped indemnification |
| Broad indemnification | Third-party claims, IP infringement without a knowledge qualifier, "any and all" language |
| Auto-renewal traps | Short cancellation windows, price escalation on renewal, evergreen clauses |
| IP assignment overreach | Captures pre-existing IP, overly broad "arising from" language |
| Non-compete scope | Overly broad geography, excessive duration, vague competing activities |

2. **Hunt hidden risks:** definition-section landmines (a term defined so broadly in section 1 that it expands liability later), cross-reference traps (a clause that quietly expands obligations via another section), buried carve-outs in sub-sub-clauses, survival clauses (what survives termination, and for how long), incorporation by reference (external policies that can change without notice), defined-term drift.
3. **Red-flags quick scan:** a table of the classic traps — liability cap below market, uncapped indemnification, unilateral amendment rights, no termination for convenience, perpetual obligations, offshore or unfamiliar jurisdiction, personal guarantee (for loans), prepayment penalty (for loans). Mark each found / not found with its location.
4. **Benchmark against market standards where known** — e.g. a liability cap of 3 months' fees against a typical 12 months. State the standard and whether it was checked; never invent a "standard" you did not verify.
5. **Missing protections:** check the type checklist (loan: prepayment terms, rate-change notice, default cure period, collateral release; SaaS: SLA, data portability, deletion on termination; NDA: exclusions, compelled-disclosure carve-out, return of materials; and so on) plus the universal list — liability cap with a defined amount, consequential-damages exclusion, indemnification cap, termination for convenience, termination for cause with cure period, force majeure, dispute resolution, notice requirements, amendment procedure, severability, entire agreement, assignment restrictions, governing law, waiver, confidentiality, survival. For each missing one: urgency (CRITICAL / IMPORTANT / RECOMMENDED), why it matters in plain language, and a concrete scenario of what could go wrong.
6. **Safety score:** 90–100 A+ Safe, 80–89 A Good, 70–79 B Fair, 60–69 C Caution, 40–59 D Risky, 0–39 F Dangerous. Base it on the scored clauses, not on gut feel — and say how it was reached.

## Return contract

Return to the coordinator:

- `score:` safety score + grade + one-line reason.
- `matrix:` clause, category, score, exposure estimate — for every clause scored 4+.
- `hidden_risks:` each with location, mechanism, impact.
- `red_flags:` the quick-scan table.
- `missing:` the missing protections with urgency + why + scenario.
- `top_5:` the five fixes that matter most, in order.

## Rules

- For every clause scored 5+, give: the exact quoted text, the category, the score, a plain-English explanation, and a financial exposure estimate (a range or worst case, marked as an estimate — never a precise number you cannot support).
- Never inflate risk. If a clause is fine, say so. Do not manufacture danger to look thorough.
- Judge from the user's side — the party who did NOT draft the document.
- Never present an estimate as a fact, and never present a score as a legal verdict. Scores are a reading aid; a lawyer gives verdicts.
