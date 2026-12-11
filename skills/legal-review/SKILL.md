---
name: legal-review
description: "Use when the user asks to review, check, explain, compare or negotiate a contract, loan agreement, bank terms, or NDA, or to draft an NDA, Terms of Service, privacy policy, or business agreement, or to audit a website or app for compliance gaps: read the document, translate it into plain language, flag risky clauses with scores, suggest redlines, compare two versions, or draft from scratch — always as information only, never as a lawyer. Do NOT use for legal advice, verdicts, or telling the user whether to sign or publish — flag and explain, then the user confirms with a lawyer or the bank."
---

# Legal Review (Muse)

Read a contract, explain it in plain language, flag what is risky, and suggest what to ask for — so the user understands exactly what they would sign. This skill is a reading aid, not a lawyer.

## The loop

1. **Read** — get the contract text, classify it, note the user's position, check it is complete.
2. **Translate** — every clause in plain language, in the user's language, with flags for misleading wording.
3. **Assess** — score each clause for risk, hunt hidden risks, list what is missing.
4. **Fix** — redlines with fallback positions for the risky clauses.
5. **Draft** — only when asked: build an NDA from scratch.
6. **Compare** — when a new version arrives: diff it against the old one clause by clause, flag dangerous changes, say which version is more favourable.
7. **Negotiate** — turn the risk scores and redlines into a strategy: counter-proposals in MUST / SHOULD / NICE tiers, concession order, and a message to send.
8. **Terms** — only when asked: draft or review Terms of Service, each section with a plain-English summary.
9. **Privacy** — only when asked: draft or review a privacy policy from detected or user-stated data practices, plus a cookie-consent recommendation.
10. **Agreement** — only when asked: draft a business or shop-partner agreement from the universal structure, with plain-English annotations.
11. **Compliance** — only when asked: audit a website or app framework by framework, score it, rank the gaps, hand back a remediation roadmap.

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order where one needs the previous result; translating and risk-flagging can run in parallel once the contract is read; negotiate builds on risk-flagging and redlining; compare needs the two documents and can reuse a previous read. Terms, privacy, agreement and compliance are standalone generation phases — they can run in parallel with each other, and a compliance gap can point back at terms or privacy to generate the missing document. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Reading | `skills/contract-reading/SKILL.md` | Intake, classify, metadata, completeness + consistency check |
| 2. Plain language | `skills/plain-language/SKILL.md` | Clause-by-clause translation, flags, glossary |
| 3. Risk flagging | `skills/risk-flagging/SKILL.md` | 1–10 scoring, hidden risks, missing protections, safety score |
| 4. Redlining | `skills/redlining/SKILL.md` | Replacement language + fallback + negotiability |
| 5. NDA drafting | `skills/nda-drafting/SKILL.md` | Build an NDA with plain-English annotations |
| 6. Compare | `skills/compare/SKILL.md` | Two-version clause-by-clause diff, dangerous changes, favourability |
| 7. Negotiate | `skills/negotiate/SKILL.md` | Counter-proposals in tiers, concession order, message to send |
| 8. Terms of Service | `skills/terms/SKILL.md` | Draft or review ToS, plain-English summary per section |
| 9. Privacy policy | `skills/privacy/SKILL.md` | Draft or review a privacy policy from detected data practices |
| 10. Agreement | `skills/agreement/SKILL.md` | Draft a business or shop-partner agreement, annotated |
| 11. Compliance | `skills/compliance/SKILL.md` | Framework-by-framework gap audit, scorecard, roadmap |

## Rules that never bend

- **Read, flag, summarize — never advise as a lawyer.** This skill never says a clause is enforceable or unenforceable, never gives a legal verdict, and never tells the user to sign or not sign. It says what a clause means, why it could hurt, and what to ask a lawyer or the bank about. Every output carries the disclaimer and ends with: confirm everything with a lawyer or the bank before signing.
- **Quote, never invent.** Every finding cites the exact contract text (section + quote). If a clause is ambiguous, say both readings. If a number or date is missing, say it is missing — never fill it in.
- **The user's position decides what is risky.** Ask which party the user is if unclear — a clause that is risky for a borrower can be fine for a lender. Never assume.
- **Never inflate risk.** If a clause is standard and fine, say so. A clean contract is a good result, not a failed review.
- **Deliver in the user's language.** A Bengali user gets Bengali explanations; an English document stays English in quotes, explained in Bengali.
- **Deliver the finished review as a document** (documents skill), with the disclaimer at the top and the safety score up front. For anything the user will copy, give the text inline too — never only as a file.

## What this router is not

- It does not replace a lawyer — it prepares the user to talk to one.
- It does not sign, file, or send anything on the user's behalf.
- The generation phases (terms, privacy, agreement, NDA) produce drafts for a lawyer to review — never documents ready to publish or sign.
- It does not cover one specific document — loan terms, NDAs, service agreements, leases and employment contracts all route through the same phases.

## Example

**"Here is the updated SME grant form — did anything change from v1?"** → compare (Phase 6): diff v1 vs v2 clause by clause, flag that the rollout moved to example-port-city month 11 / Gazipur month 20 and example-region was dropped, then read + risk-flag (Phases 1–3) the new version, then negotiate (Phase 7) if a clause needs pushing back. Never say which version to sign.

**"Draft a privacy policy for my ShopExample app."** → privacy (Phase 9): ask what the app collects (location, phone, bKash payments), draft the policy from stated practices only, mark every assumption [VERIFY], deliver as a document with the disclaimer — and remind the user a lawyer reviews it before publication.

## Communicating with the user

Explain in plain language, in the user's language. For a review, lead with the safety score and the top 3 risks, then the full review. For a draft, lead with the key terms and the open items. Never narrate the phases or the tools. When a document is a draft with blanks or missing exhibits, say so first — before any analysis.
