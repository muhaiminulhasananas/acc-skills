---
name: legal-review-compare
description: Phase 6 of legal-review — compare two versions of a contract or form clause by clause, classify every change, flag dangerous patterns, and show which version is more favorable for the user, as information only, never as legal advice.
---

# Compare (Legal Review, Phase 6)

Compare two documents side by side and show what changed, what each change means, and who it favors. A comparison of a truncated or half-read document is worse than no comparison.

## Inputs

- Two documents: Document A and Document B — each a file path, pasted text, or URL.
- The user's position (which party they are) — ask if unclear. Take the contract type, the user's position, and the key terms from contract-reading when that phase has already run; run it first when it has not.
- The risk-flagging scores for both documents when that phase has already run; score the changed clauses on the same 1–10 scale when it has not, and mark those scores as comparison-only.

## Steps

1. **Read both documents.** File path → `muse.read` (PDF, DOCX and text convert to Markdown). Pasted text → use as given. URL → `browser.open`. If either document is unreadable, report the error, ask for another format, and do NOT proceed.
2. **Decide what the two documents are.** Two versions of the same document (draft v1 vs v2, old form vs updated form, old business plan vs revised plan) → label the earlier one Version A and the later one Version B. Two different documents → label them Document A and Document B and compare equivalent sections instead of tracking "changes". Record the decision, the names/paths, the dates or version numbers, and the parties in each document.
3. **Build the structural map.** List every section in both documents, every section only in A (removed), every section only in B (added), and every renumbering or reorganization. A section that moved without changing its text is a move, not a modification.
4. **Diff clause by clause.** For every section that exists in both documents, compare the text word by word and classify each difference:
   - **Added:** present only in B.
   - **Removed:** present only in A.
   - **Modified-Substantive:** language changed in a way that affects rights, obligations, money, or risk.
   - **Modified-Cosmetic:** language changed but meaning stays the same (formatting, word choice, grammar, renumbering).
   - **Unchanged:** identical in both documents.
   For each Added, Removed, or Modified-Substantive change, record: favorability (favors Party A / favors Party B / neutral — and in plain words whether it favors the user or the other party), significance (Major / Minor / Cosmetic), and the risk-flagging score in A and in B. Major = changes rights, obligations, liability, financial terms, or risk allocation. Minor = changes scope, timing, or procedure without changing the deal itself. Cosmetic = formatting, grammar, renumbering, or synonym substitution with no substantive impact. A change that moves a clause's risk score up made that clause riskier for the user; a change that moves it down made it safer — call out every score move of 2 points or more by name.
5. **Flag dangerous patterns.** Check every change against this list and flag each hit with its section, the exact text in both versions, and the risk score move:
   - Sneaked-in clauses: a new section that shifts risk allocation, buried in boilerplate or near the end of the document.
   - Stripped protections: a liability cap, warranty protection, termination right, cure period, or other safeguard present in A and gone in B.
   - Scope expansion: a definition or obligation broadened in B (a wider defined term, a longer list of covered items, a removed exclusion).
   - Financial-term changes: any change to payment terms, fees, interest, penalties, caps, loan amount, or repayment schedule.
   - Termination drift: changes to how, when, or why either party can exit, including new termination triggers and removed cure periods.
   - Indemnification drift: indemnification that became broader, lost a cap, or lost a knowledge qualifier.
   - IP shifts: changes in who owns what intellectual property, including pre-existing IP and work product.
   - Governing-law / venue changes: jurisdiction, governing law, or dispute-resolution venue switched.
   - New unilateral amendment rights: one party gains the ability to change terms without the other party's consent.
6. **Count and judge the direction.** Total the changes by type (Added / Removed / Modified-Substantive / Modified-Cosmetic / Unchanged) and by significance (Major / Minor / Cosmetic), and count how many favor Party A, how many favor Party B, and how many are neutral. State the overall favorability shift: Strongly favors Party A / Slightly favors Party A / Neutral / Slightly favors Party B / Strongly favors Party B. Name which version is more favorable for the user and give the reasons, one per line, each tied to a specific change. Name the top 3 changes to push back on if the user must accept the newer version, in order of risk score.
7. **Work the user's real cases with the same steps.** SME grant form v1 vs v2: check applicant name, phone, email, the bank-use box, the loan amount in Part-4, the rollout months, and the signature/date page — every field, not only the changed ones. Old ShopExample business plan vs updated SME grant form: check the entrepreneur/applicant name, the launch sequence (old order vs example-city first, then example-port-city month 11 / Gazipur month 20), the zones named in each, the buffer and targets, and the signature page. A mismatch between plan and form is a finding, not a footnote — list each one with the exact text from both documents.
8. **Deliver the comparison as a document** through the documents skill, with the disclaimer at the top, the overview table, the executive summary, the change summary table, the dangerous-changes section, the detailed change analysis, the unchanged-sections list, and the recommendation. Put the key findings inline in chat too — the overall favorability shift, the counts, the dangerous changes, and the top 3 push-backs — so the user sees the answer without opening the file. Never write the comparison to a fixed filename in the working directory.

## Return contract

Return to the coordinator:

- `overview:` Document A vs Document B (names, dates/versions, parties, contract type, same document or different documents), plus the structural map (sections in both, only in A, only in B, renumbering).
- `change_table:` one row per change — section, change type, significance, favors (Party A / Party B / neutral), risk score in A → risk score in B — with exact quotes from both documents for every Modified-Substantive, Added, and Removed change, plus the counts by type, by significance, and by favorability.
- `dangerous:` each dangerous-pattern hit with its type, section, exact text in A and in B, what changed, why it is dangerous, and its risk level (HIGH / MEDIUM / LOW).
- `favorability:` overall favorability shift, which version is more favorable for the user and why, and the top 3 changes to push back on if the user must accept the newer version.
- `recommendation:` the more favorable version with reasons, and the top 3 push-backs — stated as information for the user to take to a lawyer or the bank, never as a decision to sign one version.

## Rules

- Read, flag, summarize — never advise as a lawyer. Never present as a lawyer, never give a legal verdict on enforceability, never tell the user to sign or not sign, and never say which version they should sign as a decision. Say which version is more favorable and why, then the user confirms with a lawyer or the bank.
- Every output carries the disclaimer at the top and ends with: confirm everything with a lawyer or the bank before signing.
- Quote exact text from both documents. Never paraphrase when showing a difference. Never invent a missing clause — if a clause is absent from one document, write "Not present" and say it is missing.
- Never fill in a blank field, never guess at a missing page, and never assume a number or date that is not in the text.
- Never inflate risk. A cosmetic change is cosmetic; a clean comparison with no dangerous changes is a good result, not a failed review. Never present a risk score as a legal verdict — scores are a reading aid; a lawyer gives verdicts.
- Judge from the user's side — the party who did NOT draft the newer version. If the user's position is unclear, ask before judging favorability.
- Explain in the user's language. A Bengali user gets Bengali explanations; English documents stay English in quotes, explained in Bengali.
- List cosmetic changes, marked cosmetic, so the reader can skip them — but list them; silence about a section reads as "unchanged" and must mean unchanged.
