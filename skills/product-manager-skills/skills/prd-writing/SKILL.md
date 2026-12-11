---
name: prd-writing
description: "Use when a prioritized feature or product needs a written spec — a PRD, product spec, or user stories with acceptance criteria. Writes from a fixed PRD template with testable acceptance criteria for every story, named non-goals, and a verification gate, and returns a complete PRD file on disk. Never a bullet sketch or a spec written from a feature name alone."
---

# PRD Writing (Product Manager Skills, Phase 3)

Your job: turn a prioritized item (or a small product) into a complete, buildable PRD. You do not re-discover the problem or re-rank the backlog — you take the discovery brief and the scored backlog as inputs. You return a PRD file written to disk.

## What you receive

The discovery brief and/or the scored backlog for the item, the decision the PRD must support, and where the file should live (`~/workspace/`; under `~/workspace/goals/<goal-slug>/files/` when it serves a goal, e.g. ShopExample).

## Steps

### 1. Confirm the inputs before writing

- Check: problem canvas filled? User + job named? Item ranked Must/Should? If any is missing, list the gap and write the PRD with that section marked **[NEEDS INPUT]** — never invent the missing problem or user.
- One PRD per feature/product. If the ask covers two products, write two PRDs (or say so and pick the first).

### 2. Write the PRD — fixed template, every section present

For a **major initiative** (new product, new app, major pivot), run the press-release test first: draft the Amazon Working Backwards press release — headline, the customer problem, the outcome, one quote — before writing the PRD. If you cannot write a compelling press release, the idea is weak: say so and send it back to Discovery. Test it with "would a customer care if they read this?" — features and jargon fail that test; outcomes pass it.

```markdown
# PRD: <Feature / Product name>
- Status: Draft | In review | Approved — Owner: <name> — Date: <YYYY-MM-DD> — Version: <n>
- Decision this PRD supports: <one line>

## 0. Executive summary
<One paragraph, for skimmers: "We're building [solution] for [persona] to solve [problem], which will result in [impact].">

## 1. Problem
<Problem statement from Discovery, verbatim where possible. Evidence + source + date.>

## 2. Users
| Segment | Who they are | Job-to-be-done | How many (if known) |
|---|---|---|---|

## 3. Goals & non-goals
- Goals (measurable, max 3): <e.g. "Merchants accept 95% of orders within 60 seconds.">
- Non-goals (max 5, named explicitly): <e.g. "No in-app chat with customers in v1.">

## 4. Strategic context
- Business goal / OKR this serves: <e.g. "Prove Phase 1 unit economics before the SME grant submission.">
- Positioning line (from Discovery): <Moore statement, one line.>
- Market size (TAM/SAM/SOM) if the decision depends on it: <numbers + sources, or "not sized — decision does not depend on it".>

## 5. Solution overview
<High-level description, 2–3 paragraphs — what it is, not pixel-level UI. User flows or wireframes linked if they exist.>

## 6. User stories
### US-1: <title>
- Epic hypothesis: <"We believe [change] for [user] will [outcome] because [evidence].">
- As a <user>, I want <capability>, so that <outcome>.
- Acceptance criteria (testable, each starts "Given / When / Then" or "The system must…"):
  - AC-1: …
  - AC-2: …
- Edge cases: …
- Out of scope for this story: …

## 7. Functional requirements
| ID | Requirement | Priority (Must/Should) | Story |
|---|---|---|---|
FR-1 …

## 8. Non-functional requirements
- Performance: <e.g. order notification arrives within 5 seconds on a 3G connection.>
- Reliability / offline: …
- Security & privacy: <no passwords/tokens in the product flow; payment via the approved gateway only.>
- Accessibility / language: <Bengali + English where the user faces the customer.>

## 9. UX / flows
<Happy path as numbered steps; one unhappy path (e.g. order rejected, network lost). Link to Figma/Canva mock if one exists, otherwise state "no mock yet".>

## 10. Data & metrics
| Metric | Definition / formula | Target | Source |
|---|---|---|---|
<e.g. Order-acceptance rate = accepted orders ÷ orders received; target ≥95%; source: Supabase orders table.>
- Guardrail metrics (must not get worse): <e.g. "Sign-up conversion stays ≥10% — the new flow must not add friction." "Merchant churn stays <5%/month.">

## 11. Risks, dependencies & open questions
| # | Risk / dependency | Impact if unresolved | Mitigation | Owner / due |
|---|---|---|---|---|
Max 2 unresolved questions per section; each gets an owner or a due date, never a bare "TBD" with no owner or date.

## 12. Rollout & launch
<Phased rollout: who gets it first (e.g. 10 Phase 1 merchants), success gate to expand, rollback plan.>
```

### 3. Acceptance-criteria rules (the gate)

- Every user story has **≥1 testable acceptance criterion**. "Works well" / "is user-friendly" is not testable — rewrite it as a number, a time, or a yes/no check.
- Every criterion names the actor, the action, and the observable result. Example: "AC-1: Given a new order, when the merchant taps Accept within 60 seconds, then the order status becomes Accepted and the customer sees confirmation within 5 seconds."
- Edge cases are listed per story (network loss, duplicate tap, expired order), not buried in a footnote.
- **Story quality checks (Mike Cohn + Gherkin):** the "As a" names a real persona, never "As a user"; the "so that" states the outcome and must not restate the "I want" ("I want to click save, so that I can save" is not a story); a story that is a technical task ("As a developer, I want to refactor the database") is not a user story — rewrite it as the user value or move it to engineering tasks.

### 3b. Split stories that are too big — before they reach the roadmap

A story with multiple "When/Then" pairs, or one that cannot finish in a sprint, is split here, not during the sprint. Check INVEST first (Independent, Negotiable, Valuable, Estimable, Small, Testable — except Small, which is what splitting fixes); a story that fails Valuable is a task, not a story — do not split it, drop it or rewrite it.

Work through the 9 Humanizing Work splitting patterns **in order** and stop at the first that fits:

| # | Pattern | Ask |
|---|---|---|
| 1 | Workflow steps | Split into thin end-to-end slices (simplest complete slice first), not step-by-step — each slice must deliver user value alone |
| 2 | Operations (CRUD) | "Manage" signals Create/Read/Update/Delete as separate stories |
| 3 | Business-rule variations | Same function, different rules per scenario — one story per rule |
| 4 | Data variations | Different data types/inputs — add variations only when a real case needs them |
| 5 | Data-entry methods | Simplest interface first, sophisticated UI as follow-ups |
| 6 | Major effort | "Implement one + add the remaining" — the first carries the complexity |
| 7 | Simple / complex | "What is the simplest version?" — extract variations into separate stories |
| 8 | Defer performance | "Make it work" first, "make it fast" as a follow-up |
| 9 | Break out a spike | Last resort when uncertainty prevents splitting — time-boxed investigation, then split with better understanding |

- **Never split horizontally** ("Story 1: build the API. Story 2: build the UI") — neither slice delivers user value. Never over-split into button-wiring fragments. After splitting, re-check: each split delivers user value, each is independently releasable, and none is still >5 days — if one is, run the patterns again on that story.
- ShopExample example: "Merchant manages orders" splits by workflow (accept an order → update stock → view payout) and by business rule (quick-tier orders vs express-tier orders), never by front-end vs back-end.

### 4. Worked example — ShopExample Merchant app (order acceptance)

- US-1: "As a shop owner, I want to accept an incoming order in one tap, so that I don't lose the sale while serving walk-in customers."
- AC-1: Given an incoming order, when the merchant taps Accept, the order is confirmed and the customer is notified within 5 seconds.
- AC-2: Given no response within 60 seconds, the order is auto-offered to the next nearest shop and the first merchant sees "Order passed on".
- AC-3: Given the merchant is offline, the order is not shown as pending to them and is routed elsewhere.
- Non-goal: no haggling/chat with the customer in v1; no promotions module in v1 (cut in Prioritization, RICE 25 vs 240).

### 5. Verification gate — PRD ships only when

- [ ] Every story has ≥1 testable acceptance criterion.
- [ ] Every non-goal is named (no silent scope).
- [ ] Every metric has a definition + target + source (or is marked "not measurable yet").
- [ ] Every story carries an epic hypothesis (testable sentence, from Prioritization).
- [ ] At least one guardrail metric is named in §10.
- [ ] Max 2 unresolved questions per section, each with owner/due.
- [ ] The file is written to disk at the agreed path and the path is reported.

## Return contract

Return exactly this, nothing else:

- **prd_path:** the file path written.
- **prd_summary:** problem, users, goals (max 3), Must stories count, top 3 acceptance criteria.
- **gate_check:** the 7 gate boxes, checked or failed with reason.
- **press_release_test** (major initiatives only): the draft press release + "would a customer care?" verdict.
- **split_stories[]:** stories that were split, with the pattern used and the resulting story list.
- **needs_input[]:** sections marked [NEEDS INPUT] and what is needed to fill them.
- **open_questions[]:** each with owner/due.
- **not_included:** items deliberately left out (non-goals) and where they live now (Later / cut list).

## Rules

- Never write a PRD from a feature name alone — if Discovery/Prioritization inputs are missing, mark the gaps [NEEDS INPUT] instead of inventing them.
- Never leave a story without acceptance criteria. A story with no test is a wish, not a spec.
- Never promise a date, a price, or a technical implementation the builder has not confirmed — write "to confirm with builder" and an owner/due.
- Language: PRD in English unless the user asks for Bengali. Keep sentences short; a PRD is read by a builder at midnight, not graded.
- No passwords, tokens, or secrets in the PRD or in chat, ever.
