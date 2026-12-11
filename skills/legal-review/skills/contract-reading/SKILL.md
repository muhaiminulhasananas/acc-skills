---
name: legal-review-contract-reading
description: Phase 1 of legal-review — take in a contract (file, pasted text or URL), classify its type, note the user's position, and check it is complete and internally consistent before any analysis.
---

# Contract Reading (Legal Review, Phase 1)

Get the contract text and check it is whole before anyone analyses it. A review of a truncated or blank-filled document is worse than no review.

## Inputs

- The contract as a file path, pasted text, or URL.
- The user's position (which party they are) — ask if unclear.

## Steps

1. **Read the contract.** File path → `muse.read` (PDF, DOCX and text convert to Markdown). Pasted text → use as given. URL → `browser.open`. If the contract is unreadable, report the error, ask for another format, and do NOT proceed.
2. **Classify the type** — it calibrates every later phase:

| Type | Detection signals | Key risk areas |
|---|---|---|
| Loan / credit | loan, interest, repayment, collateral, default, EMI, guarantor | Interest calculation, prepayment penalty, default triggers, collateral, personal guarantee, unilateral rate changes |
| Service agreement | services, deliverables, scope of work, retainer | Scope creep, payment terms, termination, IP ownership |
| Employment | employee, salary, benefits, at-will | Non-compete, IP assignment, severance, termination |
| NDA | confidential information, non-disclosure, receiving party | Definition breadth, duration, exclusions, remedies |
| SaaS / licence | subscription, SLA, uptime, licence grant | Auto-renewal, data ownership, liability caps, SLA penalties |
| Freelancer | independent contractor, work product | Misclassification, IP ownership, payment, kill fees |
| Partnership | partner, profit sharing, capital contribution | Dissolution, decision authority, liability allocation |
| Lease | landlord, tenant, premises, rent | Termination penalties, maintenance, renewal |
| Sales / purchase | buyer, seller, purchase price, warranty | Warranty limits, returns, indemnification |
| Investment / SAFE | investor, valuation cap, equity, convertible | Dilution, liquidation preferences, board rights |

3. **Extract metadata:** parties and roles, effective date, term/duration, governing law, total value, length (pages/sections/clauses).
4. **Pre-review checklist — flag first, before analysis:**
   - Blank fields: `$X`, `TBD`, `[amount]`, `____` placeholders — list each with its section.
   - Missing exhibits: every referenced schedule/exhibit, and which are not attached.
   - Signature status: draft or already executed.
   - Truncation: missing pages or sections.
5. **Key-terms table:** the terms that decide the deal — term, value, location (e.g. liability cap, auto-renewal, governing law, interest rate, repayment schedule).
6. **Internal consistency:** dangling cross-references (a section that points to a section that does not exist), defined-term drift (a term defined one way, used another), and direct contradictions between clauses.

## Return contract

Return to the coordinator, in a few lines:

- `type:` contract type + why.
- `position:` which party the user is.
- `metadata:` parties, dates, term, governing law, value.
- `completeness:` blanks, missing exhibits, signature status, truncation — or "complete".
- `key_terms:` the table from step 5.
- `consistency:` the issues from step 6, or "none found".
- `text:` where the full contract text is stored for the next phases.

## Rules

- Never analyse a document you have not fully read. Never guess at a missing page.
- Never fill in a blank field — report it.
- The user's position is not optional: if it is unclear, ask. Risk is relative to who is signing.
